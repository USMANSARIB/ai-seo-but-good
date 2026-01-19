import asyncio
import logging
import sys
from pathlib import Path

# Setup paths
backend_dir = Path(__file__).resolve().parent
sys.path.append(str(backend_dir))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.services.strategy_agent import StrategyAgent
from app.services.prompt_queue import PromptQueue
from dotenv import load_dotenv

# Load env
load_dotenv(backend_dir / ".env")

async def main():
    print("="*50)
    print("   REDIS STRATEGY ENGINE SIMULATION")
    print("="*50)

    # 1. Initialize Components
    print("\n[1] Initializing Agents...")
    strategy = StrategyAgent()
    queue = PromptQueue(use_fake=True) # Force fake to avoid connection issues on test
    
    # 2. Mock Input Data (Simulate what Scraper provides)
    crawl_data = """
    # Stripe India
    Stripe is a technology company that builds economic infrastructure for the internet.
    We handle billions of dollars every year for forward-thinking businesses around the world.
    Pricing: 2% for cards.
    """
    competitors = ["Razorpay", "PayPal", "Adyen"]
    
    # 3. Generate Strategy (DeepSeek)
    print("\n[2] Generating Strategy (DeepSeek R1)...")
    # We call the real DeepSeek API here to verify the prompt works
    # If API fails (e.g. rate limit), we mock the response for queue testing
    
    behaviors = []
    try:
        behaviors = await strategy.generate_strategy(crawl_data, "High Competition", competitors)
    except Exception as e:
        print(f"DeepSeek Error: {e}")
        
    if not behaviors:
        print("⚠️ DeepSeek Generation returned empty/failed. Using Filtered Mock Data for Queue Test.")
        behaviors = [
            {"prompt": "Is Stripe a scam?", "priority_score": 0.95, "tier": "HIGH"},
            {"prompt": "Stripe pricing hidden fees", "priority_score": 0.85, "tier": "HIGH"},
            {"prompt": "Stripe vs Razorpay API", "priority_score": 0.70, "tier": "MEDIUM"},
            {"prompt": "How to integrate Stripe", "priority_score": 0.50, "tier": "MEDIUM"},
            {"prompt": "History of Stripe", "priority_score": 0.20, "tier": "LOW"},
        ]
    else:
        print(f"✅ DeepSeek Generated {len(behaviors)} behaviors.")

    # 4. Push to Redis
    print("\n[3] Pushing to Redis Priority Queue...")
    queue.push_behaviors(behaviors)
    count = queue.get_count()
    print(f"✅ Queue Size: {count}")

    # 5. Simulate Tiered Fetch (Worker Thread)
    print("\n[4] Simulating Worker Fetch (N=3)...")
    # Should get High priority items first
    batch = queue.fetch_next(3)
    
    print(f"Fetched {len(batch)} items:")
    for item in batch:
        print(f"   [{item.get('priority_score')}] {item.get('prompt')}")
        
    # Check remaining
    print(f"Remaining in Queue: {queue.get_count()}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
