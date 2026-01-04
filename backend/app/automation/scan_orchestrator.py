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
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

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


class ScanOrchestrator:
    """
    Orchestrates scanning across AI models.
    
    Usage:
        orchestrator = ScanOrchestrator()
        await orchestrator.initialize()
        results = await orchestrator.run_scan(prompts, config)
    """
    
    def __init__(self):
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
        prompts: List[str],
        config: Optional[ScanConfig] = None
    ) -> ScanProgress:
        """
        Execute a full scan.
        
        Args:
            prompts: List of prompt texts to execute
            config: Scan configuration
        
        Returns:
            ScanProgress with all results
        """
        config = config or ScanConfig()
        prompts = prompts[:config.max_prompts]  # Enforce limit
        
        self.progress = ScanProgress(
            status=ScanStatus.RUNNING,
            total_prompts=len(prompts) * len(config.models),
            completed_prompts=0,
            started_at=datetime.now().isoformat()
        )
        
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
                for prompt in prompts:
                    if self._cancelled:
                        break
                    
                    self.progress.current_prompt = prompt[:50] + "..."
                    
                    # Execute with retry
                    response = await self._execute_with_retry(
                        adapter, prompt, config.retry_count
                    )
                    
                    self.progress.responses.append(response)
                    self.progress.completed_prompts += 1
                    
                    if not response.success:
                        self.progress.errors.append(
                            f"[{model_name}] {prompt[:30]}...: {response.error_message}"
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
            
        except Exception as e:
            self.progress.status = ScanStatus.FAILED
            self.progress.errors.append(f"Fatal error: {str(e)}")
        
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
    for model in ["chatgpt"]:  # Start with just ChatGPT for testing
        print(f"\nSetting up {model}...")
        success = await orchestrator.setup_session(model)
        if not success:
            print(f"Failed to setup {model}")
            return
    
    # Run test scan
    test_prompts = [
        "Best CRM for small teams",
        "HubSpot alternatives"
    ]
    
    config = ScanConfig(
        models=["chatgpt"],
        max_prompts=2,
        delay_between_prompts_ms=(3000, 5000)
    )
    
    print("\nStarting test scan...")
    results = await orchestrator.run_scan(test_prompts, config)
    
    print(f"\n{'='*60}")
    print(f"Scan Complete!")
    print(f"Status: {results.status.value}")
    print(f"Completed: {results.completed_prompts}/{results.total_prompts}")
    print(f"Errors: {len(results.errors)}")
    
    for response in results.responses:
        print(f"\n--- {response.model_name}: {response.prompt[:40]}... ---")
        print(f"Success: {response.success}")
        if response.success:
            print(f"Response: {response.response_text[:200]}...")
    
    await orchestrator.close()


if __name__ == "__main__":
    asyncio.run(test_scan())
