"""
Attribution Bridge Engine (Phase 5)

Connects anonymous AI discovery to high-value revenue.
Features:
1. Signal Correlation (Time-Match AI Scan events with Web Traffic)
2. Zero-Party Data Logic (Smart Form Fields)
3. Conversion Decay Modeling (U-Shaped)
4. AI Promo Code Generation
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import random

@dataclass
class NetworkEvent:
    event_type: str # 'scan_citation', 'web_session'
    timestamp: datetime
    source_model: Optional[str] = None
    geo_region: Optional[str] = None # e.g. 'US-East'
    session_id: Optional[str] = None

@dataclass
class AttributionResult:
    session_id: str
    attributed_source: str # 'AI_Correlation', 'Direct', 'Organic'
    confidence_score: float
    model_name: Optional[str]

class AttributionBridge:
    """
    Core Logic for correlating AI visibility with business outcomes.
    """

    def __init__(self):
        # Database or Data Store connection would go here
        pass

    # --- 1. SIGNAL CORRELATION ENGINE ---
    
    def correlate_traffic(
        self, 
        scan_events: List[NetworkEvent], 
        web_sessions: List[NetworkEvent]
    ) -> List[AttributionResult]:
        """
        Correlates exact-second AI citations with Direct Traffic spikes.
        Logic: Match Scan Time + Geo Region -> High Prob Flag.
        """
        results = []
        
        # Sort by time for efficient matching
        sorted_scans = sorted(scan_events, key=lambda x: x.timestamp)
        
        for session in web_sessions:
            if session.event_type != 'web_session': continue
            
            # Default
            attribution = AttributionResult(session.session_id, "Direct", 0.0, None)
            
            # SEARCH FOR CORRELATION
            # Look for a positive AI citation scan within 5 minutes prior to session start
            window_start = session.timestamp - timedelta(minutes=5)
            window_end = session.timestamp
            
            matched_scan = None
            
            for scan in sorted_scans:
                if window_start <= scan.timestamp <= window_end:
                    # GEO MATCH (Simulated)
                    if scan.geo_region == session.geo_region:
                         matched_scan = scan
                         break # Found a likely cause
            
            if matched_scan:
                attribution.attributed_source = "AI_Correlation"
                attribution.model_name = matched_scan.source_model
                # Confidence degrades with time distance
                delta_seconds = (session.timestamp - matched_scan.timestamp).total_seconds()
                attribution.confidence_score = max(0.95 - (delta_seconds / 300), 0.5) # 5 min decay
                
            results.append(attribution)
            
        return results

    # --- 2. ZERO-PARTY DATA INJECTION ---

    def generate_smart_form_options(self, referrer: Optional[str]) -> List[str]:
        """
        Returns dynamic "How did you hear about us?" options.
        If referrer is NULL (Direct), injects AI options.
        """
        base_options = ["Google Search", "LinkedIn", "Word of Mouth"]
        
        if not referrer or referrer.strip() == "":
            ai_options = [
                "ChatGPT / OpenAI", 
                "Perplexity Answer", 
                "Claude / Anthropic", 
                "Google Gemini",
                "AI Overview / SearchGPT"
            ]
            # Return AI options at the TOP for Direct traffic
            return ai_options + base_options
        
        return base_options

    # --- 3. CONVERSION DECAY MODELING (U-SHAPED) ---
    
    def calculate_u_shaped_credit(self, touchpoints: List[str]) -> Dict[str, float]:
        """
        Assigns credit: 40% First, 40% Last, 20% Middle.
        """
        if not touchpoints:
            return {}
            
        credit_map = {src: 0.0 for src in touchpoints}
        n = len(touchpoints)
        
        if n == 1:
            credit_map[touchpoints[0]] = 1.0
            return credit_map
            
        if n == 2:
            credit_map[touchpoints[0]] = 0.5
            credit_map[touchpoints[1]] = 0.5
            return credit_map
            
        # First Touch (Discovery)
        credit_map[touchpoints[0]] += 0.40
        
        # Last Touch (Conversion)
        credit_map[touchpoints[-1]] += 0.40
        
        # Middle
        middle_value = 0.20 / (n - 2)
        for i in range(1, n - 1):
            credit_map[touchpoints[i]] += middle_value
            
    # --- 5. REPUTATION MONITOR (Persona Health Check) ---
    def check_persona_health(self, persona_type: str) -> str:
        """
        Mock Logic: Checks if conversion rate for a specific persona is dropping.
        Input: 'THE_SKEPTIC'
        Output: 'HEALTHY' or 'DROPPING'
        """
        # In a real app, this would query the DB for:
        # SELECT conversion_rate FROM funnel WHERE persona = '{persona_type}'
        
        # Simulate a drop for "The Skeptic" to force the Reputation Loop
        if persona_type == "THE_SKEPTIC":
            return "DROPPING"
            
        return "HEALTHY"

    # --- 4. AI PROMO CODE GENERATION ---
    
    def generate_ai_promo_code(self, model: str) -> str:
        """
        Generates a traceable promo code to put in llms.txt.
        Pattern: AI-{MODEL}-{YEAR}-{RANDOM}
        """
        year = datetime.now().year
        suffix = random.randint(100, 999)
        return f"AI-{model.upper()[:3]}-{year}-{suffix}"

    def get_sql_schema(self) -> str:
        """Returns the SQL schema for attribution events."""
        return """
        CREATE TABLE attribution_events (
            id SERIAL PRIMARY KEY,
            session_id VARCHAR(255) INDEX,
            event_type VARCHAR(50), -- 'scan_citation', 'web_session', 'conversion'
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            source_model VARCHAR(50), -- 'gpt4', 'perplexity', etc.
            geo_region VARCHAR(50),
            referrer VARCHAR(255),
            promo_code_used VARCHAR(50),
            
            -- Correlation Data
            attributed_source VARCHAR(50),
            confidence_score FLOAT,
            
            -- Context
            user_agent TEXT,
            landing_page VARCHAR(255)
        );
        """

# Example Usage
if __name__ == "__main__":
    bridge = AttributionBridge()
    
    # 1. Simulate Correlation
    now = datetime.now()
    scans = [
        NetworkEvent('scan_citation', now - timedelta(seconds=20), 'Perplexity', 'US-NY')
    ]
    web_traffic = [
        NetworkEvent('web_session', now, None, 'US-NY', 'sess_123'),
        NetworkEvent('web_session', now + timedelta(hours=1), None, 'EU-LDN', 'sess_456')
    ]
    
    print("--- Signal Correlation ---")
    results = bridge.correlate_traffic(scans, web_traffic)
    for r in results:
        print(f"Session {r.session_id}: Source={r.attributed_source} (Conf: {r.confidence_score:.2f})")
        
    # 2. Smart Form
    print("\n--- Smart Form Options (Direct Traffic) ---")
    print(bridge.generate_smart_form_options(referrer=None))
    
    # 3. U-Shaped Model
    print("\n--- U-Shaped Credit ---")
    touches = ["Perplexity (AI)", "LinkedIn (Nuture)", "Direct (Return)", "Google (Brand Search)"]
    print(bridge.calculate_u_shaped_credit(touches))
    
    # 4. Promo Code
    print("\n--- Generated AI Promo Code ---")
    print(bridge.generate_ai_promo_code("perplexity"))
