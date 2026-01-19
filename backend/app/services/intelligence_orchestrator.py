"""
Intelligence Orchestrator (System Meta-Layer)

Glues the 7 Intelligence Engines together into cohesive feedback loops.
Executes the "Authority Patch" (Phase 2 -> 6) and "Reputation Loop" (Phase 5 -> 7).
"""

from typing import List, Dict, Any
from .ground_truth_vault import GroundTruthVault
from .content_authority_scorer import ContentAuthorityScorer
from .attribution_bridge import AttributionBridge
from .community_monitor import CommunityAuthorityMonitor

class IntelligenceOrchestrator:
    
    def __init__(self):
        self.vault = GroundTruthVault()
        self.scorer = ContentAuthorityScorer()
        self.attribution = AttributionBridge()
        self.community = CommunityAuthorityMonitor()

    def run_authority_patch_loop(self, correction_text: str) -> Dict[str, Any]:
        """
        Phase 2 -> Phase 6 Connection
        Takes a verified truth (GroundVault) and transforms it into 
        a deployable content patch (ContentScorer).
        """
        # 1. Generate the narrative patch (Answer-First format)
        patch_markdown = self.scorer.generate_narrative_patch(correction_text)
        
        # 2. (Mock) Deploy to llms.txt
        # In reality: with open('public/llms.txt', 'a') as f: f.write(patch_markdown)
        
        return {
            "status": "success",
            "action": "PATCH_GENERATED",
            "patch_content": patch_markdown,
            "target": "llms.txt"
        }

    def run_reputation_loop(self, persona_type: str) -> Dict[str, Any]:
        """
        Phase 5 -> Phase 7 Connection
        Checks revenue health per persona. If dropping, triggers community audit 
        to see if reddit/forums are poisoning the well.
        """
        # 1. Check Revenue Health
        health_status = self.attribution.check_persona_health(persona_type)
        
        if health_status == "HEALTHY":
            return {
                "status": "success",
                "action": "NO_ACTION_NEEDED", 
                "message": f"Revenue for {persona_type} is stable."
            }
            
        # 2. If DROPPING, trigger Community Scan
        # We search specifically for the Persona's "trigger keywords"
        # e.g. Skeptic -> "scam", "overpriced", "hidden fees"
        keywords = []
        if persona_type == "THE_SKEPTIC":
            keywords = ["scam", "waste of money", "hidden cost"]
            
        # Mock finding a thread
        found_thread = None
        if keywords:
            search_url = f"reddit.com/r/saas/search?q={keywords[0]}"
            # Mock analyze
            found_thread = self.community.analyze_thread(search_url, [{"text": "It's a scam", "upvotes": 50}])
            
        # 3. Generate Task
        tasks = []
        if found_thread:
            tasks = self.community.generate_seeding_tasks([found_thread])
            
        return {
            "status": "warning",
            "action": "REPUTATION_AUDIT_TRIGGERED",
            "reason": f"Revenue drop detected for {persona_type}",
            "findings": found_thread,
            "tasks": tasks
        }
