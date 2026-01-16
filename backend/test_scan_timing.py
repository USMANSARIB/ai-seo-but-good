
import asyncio
import sys
import os

# Ensure backend directory is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.automation.scan_orchestrator import ScanOrchestrator, ScanConfig

async def measure_performance():
    print("Initializing Scan Orchestrator...")
    orchestrator = ScanOrchestrator()
    # using headless=True to simulate actual backend run, but False helps debugging. 
    # User mentioned "error pictures" implying they see what happens or see artifacts. 
    # I'll use False to ensure it works visually if the user is watching, but mostly to ensure no weird headless detection issues for this test.
    await orchestrator.initialize(headless=False) 

    models = ["chatgpt", "perplexity", "gemini"]
    print(f"Scanning models: {models}")
    
    prompt = "What is the speed of light in vacuum? Answer in 1 short sentence."
    print(f"\n[START] Scanning with 1 prompt: '{prompt}'")
    
    config = ScanConfig(
        models=models,
        max_prompts=1,
        delay_between_prompts_ms=(1000, 2000),
        delay_between_models_ms=(2000, 3000),
        retry_count=1 # Fail fast for this test
    )
    
    try:
        # Run scan
        progress = await orchestrator.run_scan([prompt], config)
        
        print("\n" + "="*60)
        print("PERFORMANCE REPORT")
        print("="*60)
        
        for response in progress.responses:
            status = "SUCCESS" if response.success else "FAILED"
            time_sec = response.execution_time_ms / 1000.0
            
            print(f"Model: {response.model_name.upper()}")
            print(f"Status: {status}")
            print(f"Time Taken: {time_sec:.2f}s")
            
            if response.success:
                print(f"Data Extracted: YES (Length: {len(response.response_text)} chars)")
                # Sanitize output for Windows console
                safe_text = response.response_text.encode('ascii', errors='replace').decode('ascii')
                print(f"FULL RESPONSE:\n{safe_text}")
            else:
                print(f"Data Extracted: NO")
                print(f"Error: {response.error_message}")
            print("-" * 30)
            
    except Exception as e:
        print(f"An error occurred during execution: {e}")
    finally:
        await orchestrator.close()

if __name__ == "__main__":
    asyncio.run(measure_performance())
