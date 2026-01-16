import requests
import json
import sys
import time

BASE_URL = "http://localhost:8000"

def log(msg, status="INFO"):
    colors = {
        "INFO": "\033[94m",
        "SUCCESS": "\033[92m",
        "FAIL": "\033[91m",
        "RESET": "\033[0m"
    }
    print(f"{colors.get(status, '')}[{status}] {msg}{colors['RESET']}")

def test_endpoint(name, method, endpoint, payload=None):
    url = f"{BASE_URL}{endpoint}"
    log(f"Testing {name} ({endpoint})...")
    
    try:
        if method == "POST":
            response = requests.post(url, json=payload)
        else:
            response = requests.get(url)
            
        if response.status_code == 200:
            log(f"✔ {name} Passed", "SUCCESS")
            return True
        else:
            log(f"✘ {name} Failed: {response.status_code} - {response.text}", "FAIL")
            return False
    except Exception as e:
        log(f"✘ {name} Error: {str(e)}", "FAIL")
        return False

def run_suite():
    log("Starting V6 Full System Test...", "INFO")
    
    # 1. Dashboard Stats (Base Integration)
    success = test_endpoint("Dashboard Stats", "GET", "/dashboard/stats")
    
    # 2. Phase 1: Persona Orchestrator
    persona_payload = {
        "brand_name": "TestBrand",
        "product_category": "CRM",
        "features": ["AI Automation", "Free Tier"],
        "competitors": ["Salesforce"],
        "persona_type": "THE_SKEPTIC"
    }
    success &= test_endpoint("Phase 1: Persona Gen", "POST", "/prompts/persona", persona_payload)

    # 3. Phase 2: Fact Check (Vault)
    success &= test_endpoint("Phase 2: Fact Check", "POST", "/audit/fact-check", {"text": "Our CRM is free forever."})

    # 4. Phase 3: Entity Map
    entity_payload = {
        "text": "Salesforce is expensive but secure. TestBrand is cheap.",
        "brands": ["TestBrand", "Salesforce"]
    }
    success &= test_endpoint("Phase 3: Entity Map", "POST", "/audit/entity-map", entity_payload)

    # 5. Phase 4: Discovery Engine
    success &= test_endpoint("Phase 4: Discovery", "POST", "/audit/discovery", {"niche": "CRM Software"})

    # 6. Phase 5: Attribution Bridge
    success &= test_endpoint("Phase 5: Attribution", "POST", "/attribution/correlate", {"session_id": "sess_123"})

    # 7. Phase 6: Content Score
    content_payload = {
        "url": "http://test.com",
        "content": "Price is $50. We support SSO.",
        "content_type": "text"
    }
    success &= test_endpoint("Phase 6: Content Audit", "POST", "/audit/content-score", content_payload)

    # 8. Phase 7: Community Monitor
    success &= test_endpoint("Phase 7: Community", "POST", "/audit/community", {"thread_url": "http://reddit.com/r/saas/test"})

    if success:
        log("\n★ ALL SYSTEMS GO. V6 DEPLOYMENT READY.", "SUCCESS")
    else:
        log("\n⚠ SOME TESTS FAILED. CHECK LOGS.", "FAIL")

if __name__ == "__main__":
    try:
        run_suite()
    except KeyboardInterrupt:
        pass
