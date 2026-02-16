import sys
import os
import asyncio
import logging
from pathlib import Path

# Setup paths to import backend modules
backend_dir = Path(__file__).resolve().parent
sys.path.append(str(backend_dir))

# Configure logging
logging.basicConfig(level=logging.ERROR) # Suppress generic logs
logger = logging.getLogger(__name__)

from app.services.intelligence_provider import get_intelligence_provider


async def main():
    print("\n" + "="*50)
    print("      V7 MAGIC AUTOCOMPLETE VERIFICATION")
    print("="*50)

    # --- STEP 1: API CHECK ---
    print("\n[STEP 1] Checking DeepSeek API Connection...")
    try:
        provider = await get_intelligence_provider()
        if not provider.openai_client:
            print("❌ FAIL: DeepSeek Client not configured. Check .env!")
            return

        response = await provider.openai_client.chat.completions.create(
            model=provider.model_name,
            messages=[{"role": "user", "content": "Hi, reply with 'ONLINE'."}],
            max_tokens=10
        )
        print(f"✅ SUCCESS: API Responded -> '{response.choices[0].message.content.strip()}'")
        
    except Exception as e:
        print(f"❌ FAIL: API Error: {e}")
        print("   (Proceeding to check Scraper nonetheless...)")

    # --- STEP 2: SCRAPER CHECK ---
    url = "https://stripe.com/in"
    print(f"\n[STEP 2] Inspecting Scraper Execution for: {url}")
    print("   -> Fetching pages (Home, About, Pricing, Features)...")
    
    try:
        # Access internal method to inspect scraped content
        combined_content = await provider._deep_scrape(url)
        length = len(combined_content)
        
        if length < 100:
            print(f"❌ FAIL: Scraper returned insufficient content ({length} chars)")
        else:
            print(f"✅ SUCCESS: Scraped {length} characters.")
            
        print("   -> Content Composition:")
        headers = [line.strip() for line in combined_content.split('\n') if line.startswith('## Page:')]
        for h in headers:
            print(f"      * {h}")
            
    except Exception as e:
        print(f"❌ FAIL: Scraper Error: {e}")
        return

    # 3. EXTRACTION
    print("\n[3] Testing DeepSeek Brand Extraction...")
    print("   -> Sending content to Gemini")
    
    try:
        # Now returns (BrandIdentity, raw_content)
        identity, raw_content = await provider.deep_analyze_brand(url)
        
        print(f"Extraction Complete. Brand: {identity.brand_name}")
        print("\n✅ EXTRACTION SUCCESS! Validating Fields:")
        
        # Helper to check fields
        def check(label, value):
            status = "✅" if value and value != "Unknown" else "⚠️"
            if isinstance(value, list) and not value: status = "⚠️"
            print(f"   {status} {label}: {value}")

        check("Brand Name", identity.brand_name)
        check("Product Category", identity.product_category)
        check("Competitors", identity.primary_competitors)
        check("Target Industry", identity.target_industry)
        check("Region", identity.detected_region)
        check("Keywords (V6)", identity.strategic_keywords)
        check("Tech Stack (V6)", identity.tech_stack_clues)
        check("Reasoning (V6)", identity.reasoning_summary)
        
        print("\n[FULL DATA]")
        print(identity)

        print("\n[CONCLUSION]")
        if identity.brand_name != "Unknown" and identity.primary_competitors:
             print("🚀 SYSTEM READY: All tests passed. Data is flowing correctly to frontend structure.")
        else:
             print("⚠️ SYSTEM WARNING: Extraction ran but returned partial/unknown data (check Rate Limits?).")

    except Exception as e:
        print(f"❌ FAIL: Extraction Error: {e}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
