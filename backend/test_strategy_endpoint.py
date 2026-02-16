"""
Test script to diagnose /onboarding/strategy/preview endpoint
"""
import asyncio
import httpx
import json
import traceback

async def test_preview():
    url = "http://127.0.0.1:8000/onboarding/strategy/preview"
    payload = {
        "website": "flipkart.com",
        "sample_size": 5,
        "market_context": "E-commerce in India",
        "competitors": ["Amazon"]
    }
    
    print("="*50)
    print("Testing /onboarding/strategy/preview")
    print("="*50)
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            print("\n[1] Sending request...")
            response = await client.post(url, json=payload)
            
            print(f"\n[2] Response Status: {response.status_code}")
            print(f"[3] Response Headers: {dict(response.headers)}")
            print(f"[4] Response Body: {response.text[:1000]}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n✅ SUCCESS! Got {data.get('count', 0)} behaviors")
            else:
                print(f"\n❌ FAILED! Status {response.status_code}")
                
    except Exception as e:
        print(f"\n❌ EXCEPTION: {e}")
        print(traceback.format_exc())

if __name__ == "__main__":
    asyncio.run(test_preview())
