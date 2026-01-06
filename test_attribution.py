"""
Test Revenue Attribution Endpoint

Validates the correlation logic between AI scans and Revenue/Traffic data.
"""

import httpx
import json

def test_attribution():
    print("Testing Attribution Report Endpoint...")
    print("=" * 60)
    
    try:
        response = httpx.get("http://127.0.0.1:8000/attribution/report", timeout=30.0)
        
        if response.status_code == 200:
            report = response.json()
            print("\n[SUCCESS] Attribution Report Generated Successfully!\n")
            
            summary = report["summary"]
            print(f"--- Executive Summary ---")
            print(f"Attributed Revenue: ${summary['total_attributed_revenue']:,}")
            print(f"Pipeline Generated: ${summary['total_pipeline_generated']:,}")
            print(f"AI Referral Traffic: {summary['ai_referral_traffic']} sessions")
            print(f"Attribution Score: {summary['attribution_score']}/100")
            
            print(f"\n--- 1. Hidden Journey (Direct Traffic Analysis) ---")
            print(f"Found {report['hidden_journey']['detected_spikes']} correlated traffic spikes")
            if report['hidden_journey']['matches']:
                match = report['hidden_journey']['matches'][0]
                print(f"Example Spike: {match['estimated_visitors']} visitors at {match['traffic_spike_time']}")
            
            print(f"\n--- 2. Referral UTMs ---")
            for source in report['referrals']['sources']:
                print(f"- {source['source']} / {source['medium']}: {source['sessions']} sessions")
                
            print(f"\n--- 3. Lead Attribution ---")
            print(f"Total AI Leads: {report['leads']['total_leads']}")
            if report['leads']['details']:
                lead = report['leads']['details'][0]
                print(f"Example Lead: {lead['company']} (via {lead['source_field']}) - Value: ${lead['deal_value']:,}")
                
            print(f"\n--- 4. Halo Effect ---")
            print(f"Correlation: {report['halo_effect']['correlation_score']}")
            print(f"SoM Trend: {report['halo_effect']['som_trend']}")
            print(f"Search Trend: {report['halo_effect']['branded_search_trend']}")
            
        else:
            print(f"[ERROR] Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"[ERROR] Exception: {str(e)}")

if __name__ == "__main__":
    test_attribution()
