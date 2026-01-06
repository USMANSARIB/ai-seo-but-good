"""
Knowledge Patcher Service (Intelligence Layer)

Detects hallucinations and identifies authoritative sources for truth correction.
Part of the 2026 'Knowledge Patching' market requirement.
"""

from typing import List, Dict, Optional
import re

class KnowledgePatcher:
    """
    Analyzes AI responses for factual consistency against brand-provided truth.
    """
    
    def __init__(self, brand_info: Dict):
        self.brand_info = brand_info
        # Simplified truth set for MVP
        self.ground_truth = {
            "name": brand_info.get("name"),
            "features": brand_info.get("features", []),
            "pricing": brand_info.get("pricing", "Contact sales"),
            "website": brand_info.get("domain")
        }

    def detect_hallucinations(self, ai_response: str) -> List[Dict]:
        """
        Scans AI response for potential inaccuracies.
        """
        hallucinations = []
        text = ai_response.lower()
        
        # 1. Check for pricing hallucinations
        # If AI mentions price but we don't have price listed (except 'contact sales')
        price_matches = re.findall(r'\$\d+', text)
        if price_matches and "contact sales" in self.ground_truth["pricing"].lower():
            hallucinations.append({
                "type": "pricing_hallucination",
                "severity": "high",
                "detected_claim": f"Mentioned price: {price_matches[0]}",
                "ground_truth": self.ground_truth["pricing"],
                "correction_source": "https://{}/pricing".format(self.ground_truth["website"])
            })
            
        # 2. Check for missing feature claims
        # Simplified: If AI says we lack a feature we actually have
        negation_patterns = [
            r"(does not|doesn't|lacks|missing|no) (have|support|offer) ([\w\s]+)"
        ]
        for pattern in negation_patterns:
            matches = re.search(pattern, text)
            if matches:
                 possible_feature = matches.group(3).strip()
                 # Check if any known feature is mentioned in the negated phrase
                 matched_feature = next((f for f in self.ground_truth["features"] if f.lower() in possible_feature.lower()), None)
                 
                 if matched_feature:
                     hallucinations.append({
                         "type": "feature_negation",
                         "severity": "critical",
                         "detected_claim": matches.group(0),
                         "ground_truth": "Successfully supports {}".format(matched_feature),
                         "correction_source": "Documentation: https://{}/docs".format(self.ground_truth["website"])
                     })

        return hallucinations

    def identify_patch_targets(self, ai_mentions: List[Dict]) -> List[Dict]:
        """
        Identifies which external authorities need updating based on AI citations.
        """
        targets = []
        
        # High-authority targets for 2026
        AUTHORITIES = {
            "wikidata.org": "Wikidata (Structured Knowledge Graph)",
            "wikipedia.org": "Wikipedia (Narrative Source)",
            "crunchbase.com": "Crunchbase (Financial/Org Source)",
            "trustpilot.com": "Trustpilot (Social Proof Source)",
            "g2.com": "G2 (B2B Review Source)"
        }
        
        for mention in ai_mentions:
            for citation in mention.get("citations", []):
                for domain, name in AUTHORITIES.items():
                    if domain in citation.lower():
                        targets.append({
                            "domain": domain,
                            "name": name,
                            "citation": citation,
                            "action": "Update profile on {} to correct AI training data.".format(name)
                        })
                        
        return targets
