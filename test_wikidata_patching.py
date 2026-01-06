"""
Test Wikidata Patching Module

Validates the ability to search Wikidata and draft updates.
"""

import httpx
import asyncio

async def test_wikidata_module():
    print("Testing Wikidata Patching...")
    
    # 1. Search for a brand
    brand = "ModelScope" # Likely won't exist, or will find generic
    print(f"\n[1] Searching for '{brand}'...")
    
    async with httpx.AsyncClient() as client:
        # Searching generic 'Google' to ensure we get results
        response = await client.get("http://127.0.0.1:8000/patch/wikidata/search?query=Google")
        if response.status_code == 200:
            results = response.json().get("results", [])
            print(f"[SUCCESS] Found {len(results)} entities.")
            if results:
                entity = results[0]
                print(f"   Top: {entity['label']} ({entity['id']}) - {entity.get('description', 'No desc')}")
                
                # 2. Draft a Patch for this entity
                print(f"\n[2] Drafting Patch for {entity['id']} (Website Update)...")
                draft_payload = {
                    "entity_id": entity['id'],
                    "property_id": "P856", # Official Website
                    "new_value": "https://google.com/new-ai-home"
                }
                
                res_draft = await client.post("http://127.0.0.1:8000/patch/wikidata/draft", json=draft_payload)
                if res_draft.status_code == 200:
                    draft = res_draft.json().get("draft")
                    print("[SUCCESS] Draft Created:")
                    print(f"   Action: {draft['action']}")
                    print(f"   Old Values: {draft['old_values']}")
                    print(f"   New Value: {draft['new_value']}")
                    print(f"   Reason: {draft['reason']}")
                    
                    # 3. Apply Patch
                    print(f"\n[3] Applying Patch (Simulation)...")
                    res_apply = await client.post("http://127.0.0.1:8000/patch/wikidata/apply", json={"draft": draft})
                    if res_apply.status_code == 200:
                        result = res_apply.json()
                        print(f"[SUCCESS] Status: {result['status']}")
                        print(f"   Message: {result['message']}")
                    else:
                         print(f"[ERROR] Apply Failed: {res_apply.text}")
                else:
                    print(f"[ERROR] Draft Failed: {res_draft.text}")
        else:
             print(f"[ERROR] Search Failed: {response.text}")

if __name__ == "__main__":
    asyncio.run(test_wikidata_module())
