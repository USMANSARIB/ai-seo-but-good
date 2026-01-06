"""
Attribution Connectors

Handles connections to external analytics and CRM platforms.
Currently mocks data for MVP/Demo purposes.
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
import random

class GA4Connector:
    """
    Simulates fetching data from Google Analytics 4.
    Tracks 'Direct' traffic spikes and 'Referral' traffic from AI sources.
    """
    
    def __init__(self, property_id: str = "mock_property"):
        self.property_id = property_id
        
    def get_direct_traffic_spikes(self, date: datetime) -> List[Dict]:
        """
        Returns hourly direct traffic data for correlation analysis.
        Mock logic: Generates random traffic with occasional spikes.
        """
        spikes = []
        base_traffic = 50
        
        # Simulate 24 hours of data
        for hour in range(24):
            # 20% chance of a spike
            is_spike = random.random() > 0.8
            volume = base_traffic + (random.randint(50, 150) if is_spike else random.randint(-10, 10))
            
            spikes.append({
                "timestamp": date.replace(hour=hour, minute=0).isoformat(),
                "volume": volume,
                "is_spike": is_spike,
                "spike_magnitude": volume / base_traffic if is_spike else 1.0
            })
            
        return spikes

    def get_ai_referrals(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """
        Returns traffic sessions with utm_source='ai' or referring_domain='perplexity.ai'.
        """
        return [
            {"source": "gpt4", "medium": "referral", "campaign": "citation_link", "sessions": random.randint(10, 50)},
            {"source": "perplexity", "medium": "organic", "sessions": random.randint(20, 80)},
            {"source": "gemini", "medium": "referral", "sessions": random.randint(5, 20)}
        ]

class CRMConnector:
    """
    Simulates fetching lead data from a CRM (HubSpot/Salesforce).
    looks for "AI" mentions in 'How did you hear about us?' fields.
    """
    
    def __init__(self, api_key: str = "mock_key"):
        self.api_key = api_key
        
    def get_attributed_leads(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """
        Returns leads that explicitly mentioned AI sources.
        """
        leads = []
        # Generate 5-10 mock leads
        for i in range(random.randint(5, 10)):
            source = random.choice(["ChatGPT", "Perplexity", "Google Gemini", "AI Search"])
            deal_value = random.choice([1000, 5000, 15000, 50000])
            
            leads.append({
                "lead_id": f"lead_{1000+i}",
                "created_at": (datetime.now() - timedelta(days=random.randint(0, 7))).isoformat(),
                "source_field": source,
                "deal_value": deal_value,
                "company": f"Mock Co {i}",
                "status": random.choice(["New", "Qualified", "Closed Won"])
            })
        
        return leads
