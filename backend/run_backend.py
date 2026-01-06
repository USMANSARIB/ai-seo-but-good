
import asyncio
import sys
import uvicorn

if __name__ == "__main__":
    if sys.platform == 'win32':
        print("Enforcing WindowsProactorEventLoopPolicy for Playwright compatibility...")
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    # Run the FastAPI app
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
