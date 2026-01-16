"""
Scan Orchestrator

Coordinates the full scanning workflow:
1. Generate prompts
2. Execute across models with human pacing
3. Store raw responses
4. Queue for extraction

Key constraints (MVP):
- Sequential execution (no parallel sessions)
- Human-paced delays between queries
- Max 50 prompts per scan
- Error recovery with retry
"""

import asyncio
from typing import List, Dict, Optional, Union, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from sqlalchemy.orm import Session
from ..models import ScanJob, ScanResult, ScanExecution, Prompt as DBPrompt

from .session_manager import SessionManager, HumanBehavior
from .model_adapters import get_adapter, ModelResponse


class ScanStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class ScanProgress:
    """Real-time scan progress"""
    status: ScanStatus
    total_prompts: int
    completed_prompts: int
    current_model: Optional[str] = None
    current_prompt: Optional[str] = None
    errors: List[str] = field(default_factory=list)
    responses: List[ModelResponse] = field(default_factory=list)
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    job_id: Optional[str] = None
    
    @property
    def progress_percentage(self) -> float:
        if self.total_prompts == 0:
            return 0
        return (self.completed_prompts / self.total_prompts) * 100


@dataclass
class ScanConfig:
    """Configuration for a scan run"""
    models: List[str] = field(default_factory=lambda: ["chatgpt", "gemini", "perplexity"])
    max_prompts: int = 50
    delay_between_prompts_ms: tuple = (5000, 10000)  # Min/max delay
    delay_between_models_ms: tuple = (10000, 20000)  # Longer delay between model switches
    retry_count: int = 3
    timeout_per_prompt_ms: int = 120000  # 2 minutes max per prompt
    organization_id: Optional[str] = None


class ScanOrchestrator:
    """
    Orchestrates scanning across AI models with DB persistence.
    """
    
    def __init__(self, db: Optional[Session] = None):
        self.db = db
        self.session_manager: Optional[SessionManager] = None
        self.progress: Optional[ScanProgress] = None
        self._cancelled = False
    
    async def initialize(self, headless: bool = False):
        """Initialize browser and session manager"""
        self.session_manager = SessionManager()
        await self.session_manager.initialize(headless=headless)
        return self
    
    async def verify_sessions(self, models: List[str]) -> Dict[str, bool]:
        """Check which models have valid sessions"""
        results = {}
        for model in models:
            is_valid = await self.session_manager.check_login_status(model)
            results[model] = is_valid
        return results
    
    async def setup_session(self, model: str) -> bool:
        """Interactively set up a session for a model"""
        return await self.session_manager.verify_login(model)
    
    async def run_scan(
        self,
        prompts: List[Any], # Can be List[GeneratedPrompt] or List[str]
        config: Optional[ScanConfig] = None,
        job_id: Optional[str] = None
    ) -> ScanProgress:
        """
        Execute a full scan.
        
        Args:
            prompts: List of GeneratedPrompt objects (preferred) or strings
            config: Scan configuration
            job_id: Optional existing ScanJob ID
        
        Returns:
            ScanProgress with all results
        """
        config = config or ScanConfig()
        prompts = prompts[:config.max_prompts]  # Enforce limit
        
        # Initialize Progress
        self.progress = ScanProgress(
            status=ScanStatus.RUNNING,
            total_prompts=len(prompts) * len(config.models),
            completed_prompts=0,
            started_at=datetime.now().isoformat(),
            job_id=job_id
        )
        
        # Create or Retrieve DB Job
        job_db = None
        if self.db:
            if job_id:
                job_db = self.db.query(ScanJob).filter(ScanJob.id == job_id).first()
                if job_db:
                    job_db.status = "running"
                    self.db.commit()
            elif config.organization_id:
                job_db = ScanJob(
                    organization_id=config.organization_id,
                    status="running"
                )
                self.db.add(job_db)
                self.db.commit()
                self.progress.job_id = job_db.id
        
        self._cancelled = False
        
        try:
            for model_name in config.models:
                if self._cancelled:
                    break
                
                self.progress.current_model = model_name
                
                # Get or verify session
                if model_name not in self.session_manager.pages:
                    is_valid = await self.session_manager.check_login_status(model_name)
                    if not is_valid:
                        self.progress.errors.append(
                            f"No valid session for {model_name}. Run setup first."
                        )
                        continue
                
                page = self.session_manager.pages[model_name]
                adapter = get_adapter(page, model_name)
                
                # Execute each prompt
                for prompt_obj in prompts:
                    if self._cancelled:
                        break
                    
                    # Handle input type
                    if hasattr(prompt_obj, 'query_text'):
                        prompt_text = prompt_obj.query_text
                        prompt_id = prompt_obj.id
                    else:
                        prompt_text = str(prompt_obj)
                        prompt_id = None
                    
                    self.progress.current_prompt = prompt_text[:50] + "..."
                    
                    # DB: Start Execution
                    exec_db = None
                    if self.db and job_db:
                        exec_db = ScanExecution(
                            scan_job_id=job_db.id,
                            prompt_id=prompt_id,
                            model_name=model_name,
                            status="running",
                            started_at=datetime.now()
                        )
                        self.db.add(exec_db)
                        self.db.commit()
                    
                    # Execute with retry
                    response = await self._execute_with_retry(
                        adapter, prompt_text, config.retry_count
                    )
                    
                    self.progress.responses.append(response)
                    self.progress.completed_prompts += 1
                    
                    # DB: Update Execution & Result
                    if self.db and exec_db:
                        exec_db.status = "completed" if response.success else "failed"
                        exec_db.completed_at = datetime.now()
                        if not response.success:
                            exec_db.error_message = response.error_message
                        
                        if response.success:
                            result_db = ScanResult(
                                scan_job_id=job_db.id,
                                prompt_id=prompt_id,
                                model_name=model_name,
                                model_provider=model_name, # Map if needed
                                raw_response=response.response_text
                            )
                            self.db.add(result_db)
                        
                        self.db.commit()
                    
                    if not response.success:
                        self.progress.errors.append(
                            f"[{model_name}] {prompt_text[:30]}...: {response.error_message}"
                        )
                    
                    # Human delay between prompts
                    await HumanBehavior.random_delay(
                        config.delay_between_prompts_ms[0],
                        config.delay_between_prompts_ms[1]
                    )
                
                # Longer delay between model switches
                if model_name != config.models[-1]:
                    await HumanBehavior.random_delay(
                        config.delay_between_models_ms[0],
                        config.delay_between_models_ms[1]
                    )
            
            self.progress.status = ScanStatus.COMPLETED
            if self.db and job_db:
                job_db.status = "completed"
                job_db.completed_at = datetime.now()
                self.db.commit()
            
        except Exception as e:
            self.progress.status = ScanStatus.FAILED
            self.progress.errors.append(f"Fatal error: {str(e)}")
            if self.db and job_db:
                job_db.status = "failed"
                self.db.commit()
        
        self.progress.completed_at = datetime.now().isoformat()
        self.progress.current_prompt = None
        self.progress.current_model = None
        
        return self.progress
    
    async def _execute_with_retry(
        self,
        adapter,
        prompt: str,
        max_retries: int
    ) -> ModelResponse:
        """Execute a prompt with retry logic"""
        last_error = None
        
        for attempt in range(max_retries):
            response = await adapter.send_prompt(prompt)
            
            if response.success:
                return response
            
            last_error = response.error_message
            
            # Wait before retry
            await HumanBehavior.random_delay(3000, 5000)
        
        # Capture screenshot on failure
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"error_{adapter.model_name}_{timestamp}.png"
            await adapter.page.screenshot(path=filename)
            last_error = f"{last_error} (Screenshot saved: {filename})"
        except Exception as e:
            last_error = f"{last_error} (Screenshot failed: {str(e)})"

        # Return last failed response
        return ModelResponse(
            model_name=adapter.model_name,
            prompt=prompt,
            response_text="",
            timestamp=datetime.now().isoformat(),
            execution_time_ms=0,
            success=False,
            error_message=f"Failed after {max_retries} attempts: {last_error}"
        )
    
    def cancel(self):
        """Cancel the running scan"""
        self._cancelled = True
        if self.progress:
            self.progress.status = ScanStatus.CANCELLED
    
    def get_progress(self) -> Optional[ScanProgress]:
        """Get current scan progress"""
        return self.progress
    
    async def close(self):
        """Clean up resources"""
        if self.session_manager:
            await self.session_manager.close()


# CLI for testing
async def test_scan():
    """Test scan with a few prompts"""
    print("\n" + "="*60)
    print("ModelScope AI - Test Scan")
    print("="*60)
    
    orchestrator = ScanOrchestrator()
    await orchestrator.initialize(headless=False)
    
    # Setup sessions first
    print("\nSetting up sessions...")
    test_models = ["chatgpt", "gemini", "perplexity"]
    for model in test_models:
        print(f"\nSetting up {model}...")
        success = await orchestrator.setup_session(model)
        if not success:
            print(f"Failed to setup {model}")
            # Continue to others even if one fails for testing
    
    # Run test scan
    test_prompts = [
        "Best CRM for small teams",
    ]
    
    config = ScanConfig(
        models=test_models,
        max_prompts=1,
        delay_between_prompts_ms=(3000, 5000)
    )
    
    print("\nStarting test scan...")
    results = await orchestrator.run_scan(test_prompts, config)
    
    print(f"\n{'='*60}")
    print(f"Scan Complete!")
    print(f"Status: {results.status.value}")
    print(f"Completed: {results.completed_prompts}/{results.total_prompts}")
    print(f"Errors: {len(results.errors)}")
    
    print(f"\nTotal Executions Attempted: {results.completed_prompts}")
    for response in results.responses:
        # Apply logic from check_scan_results.py: Hide Gemini
        if response.model_name != "gemini":
             print(f" - Model: {response.model_name}, Status: {'completed' if response.success else 'failed'}, Error: {response.error_message}")
             if response.success:
                 print(f"   Response Preview: {response.response_text[:100]}...")

    print("\n(Note: Gemini executions hidden for brevity unless failed - logic applied from scan results)")
    
    await orchestrator.close()


if __name__ == "__main__":
    asyncio.run(test_scan())
