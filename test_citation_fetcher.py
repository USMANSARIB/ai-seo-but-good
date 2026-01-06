"""
Test Citation Content Fetcher

Validates the citation fetching and analysis functionality.
"""

import asyncio
import httpx

async def test_citation_fetcher():
    """Test the citation fetcher endpoint"""
    
    # Test URLs (real public sites)
    test_data = {
        "urls": [
            "https://en.wikipedia.org/wiki/Customer_relationship_management",
            "https://www.salesforce.com",
            "https://httpbin.org/status/404"  # This will fail, testing error handling
        ],
        "brand_name": "Salesforce"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "http://127.0.0.1:8000/citations/fetch",
            json=test_data
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        
        print(f"\n=== Citation Fetch Results ===")
        print(f"Total URLs: {result['total_urls']}")
        print(f"Successful Fetches: {result['successful_fetches']}")
        
        print(f"\n=== Individual Citations ===")
        for i, item in enumerate(result['citations'], 1):
            citation = item['citation']
            print(f"\n[{i}] URL: {citation['url']}")
            print(f"    Status: {citation.get('status', 'N/A')}")
            
            if citation.get('status') == 200:
                print(f"    Title: {citation.get('title', 'N/A')[:80]}...")
                print(f"    Word Count: {citation.get('word_count', 0)}")
                print(f"    Domain: {citation.get('domain', 'N/A')}")
                
                if item.get('brand_analysis'):
                    ba = item['brand_analysis']
                    print(f"    Brand Mentioned: {ba['brand_mentioned']}")
                    print(f"    Mention Count: {ba['mention_count']}")
                    print(f"    Sentiment: {ba['sentiment_proxy']}")
            else:
                print(f"    Error: {citation.get('error', 'Unknown')}")
        
        return result

if __name__ == "__main__":
    print("Testing Citation Content Fetcher...")
    print("=" * 60)
    result = asyncio.run(test_citation_fetcher())
    print("\n" + "=" * 60)
    print("Test Complete!")
