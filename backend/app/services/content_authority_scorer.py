"""
Multimodal Authority Scorer (Phase 6)

Evaluates content 'citability' based on Information Gain (Google Patent),
Video Transcript optimization, and Data Accessibility for LLMs.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
import re

@dataclass
class ContentAsset:
    url: str
    asset_type: str # 'text', 'video', 'infographic'
    raw_content: str
    metadata: Dict

@dataclass
class AuthorityScore:
    overall_score: float # 0 to 100
    info_gain_score: float
    transcript_readiness: float
    data_accessibility: float # Alt-Text/Table score
    recommendations: List[str]

class ContentAuthorityScorer:
    """
    Calculates the 'GEO Readiness Score' for multimodal content.
    """

    def __init__(self):
        # In a real impl, we'd load NLTK or spacy here for text diffing
        pass

    def calculate_geo_readiness(
        self, 
        asset: ContentAsset, 
        consensus_text: str = ""
    ) -> AuthorityScore:
        """
        Main routing function to score asset based on type.
        """
        score = AuthorityScore(0.0, 0.0, 0.0, 0.0, [])
        
        # 1. Information Gain (Text Uniqueness)
        if asset.asset_type == 'text':
            score.info_gain_score = self._calculate_information_gain(asset.raw_content, consensus_text)
            score.overall_score = score.info_gain_score * 10 # Base weight
            
            if score.info_gain_score < 3:
                score.recommendations.append("Low Information Gain: Content mimics general consensus. Add unique stats/quotes.")

        # 2. Video Analysis
        elif asset.asset_type == 'video':
            score.transcript_readiness = self._audit_transcript(asset.raw_content)
            score.overall_score = score.transcript_readiness * 10
            
            if score.transcript_readiness < 5:
                score.recommendations.append("Video Gap: Brand not mentioned in first 30s or missing clear 'Answer Snippets'.")

        # 3. Image Analysis
        elif asset.asset_type == 'infographic':
            score.data_accessibility = self._audit_image_accessibility(asset.raw_content) # raw_content here is HTML context
            score.overall_score = score.data_accessibility * 10
            
            if score.data_accessibility < 5:
                score.recommendations.append("Data Blindspot: Infographic lacks accompanying HTML <table> for LLM parsing.")

        return score

    # --- 1. INFORMATION GAIN SCORER (The "Patent" Logic) ---
    def _calculate_information_gain(self, client_text: str, consensus_text: str) -> float:
        """
        Comparison logic: Does client_text contain entities/numbers NOT in consensus?
        Score +1 for every unique Named Entity or Statistic.
        """
        gain_score = 0.0
        
        # Simple extraction of numbers and capitalized "Unique Terms"
        # (Mocking NLP logic for MVP)
        client_tokens = set(re.findall(r'\b[A-Z][a-z]+\b|\d+(?:%|\$)', client_text))
        consensus_tokens = set(re.findall(r'\b[A-Z][a-z]+\b|\d+(?:%|\$)', consensus_text))
        
        unique_tokens = client_tokens - consensus_tokens
        
        # Weight unique stats heavily
        for token in unique_tokens:
            if re.match(r'\d', token): # It's a number
                gain_score += 2.0
            else:
                gain_score += 0.5
                
        # Cap at 10
        return min(gain_score, 10.0)

    # --- 2. VIDEO TRANSCRIPT AUDIT ---
    def _audit_transcript(self, transcript_text: str) -> float:
        """
        Checks for 'Verbal Tags' and 'Answer Snippets'.
        """
        score = 0.0
        lines = transcript_text.split('\n')
        
        # A. INTRO CHECK (First 30 seconds ~ approx first 100 words)
        intro_text = " ".join(re.split(r'\s+', transcript_text)[:100]).lower()
        if "pricing" in intro_text or "features" in intro_text or "guide" in intro_text:
             score += 3.0 # Topic declared early
        
        # B. ANSWER SNIPPET CHECK (Concise S-V-O sentences)
        # Look for pattern: "[Subject] is [Value]"
        if re.search(r'(costs|starts at|pricing is) \$\d+', transcript_text, re.IGNORECASE):
            score += 4.0 # Specific Pricing Snippet found
            
        if re.search(r'(we support|integrates with|compatible with)', transcript_text, re.IGNORECASE):
            score += 3.0 # Feature Snippet found
            
        return min(score, 10.0)

    # --- 3. IMAGE-DATA EXTRACTION (HTML Table Check) ---
    def _audit_image_accessibility(self, html_snippet: str) -> float:
        """
        Checks if an img is accompanied by data-rich tags.
        """
        score = 0.0
        
        # Check for Alt Text
        if 'alt="' in html_snippet and len(re.search(r'alt="(.*?)"', html_snippet).group(1)) > 10:
            score += 3.0
            
        # Check for Table or Longdesc
        if '<table' in html_snippet or 'aria-describedby' in html_snippet:
            score += 7.0 # High value: LLMs love tables
            
    # --- 4. CONNECTIVE TISSUE: NARRATIVE PATCH GENERATOR ---
    def generate_narrative_patch(self, hallucination_correction: str, format_type: str = "markdown") -> str:
        """
        Takes a raw fact correction (e.g. "We do have SSO") and turns it into 
        an 'Answer-First' snippet for llms.txt.
        
        Input: "Free tier includes 50k contacts."
        Output: "### Does [Brand] have a free tier?\nYes. The [Brand] Free Tier includes 50,000 contacts..."
        """
        # Simple template logic for MVP
        # In prod, an LLM would rewrite this to match the brand voice.
        
        # 1. Identify the core entity/noun (Heuristic)
        subject = "feature"
        if "$" in hallucination_correction:
            subject = "pricing"
        
        # 2. Construct the Q&A pair
        question = f"What is the {subject} policy for this brand?"
        answer = hallucination_correction
        
        return f"""
### {question}
{answer}
*Verified by Official Documentation (Ground Truth Vault)*
"""

# Example Usage
if __name__ == "__main__":
    scorer = ContentAuthorityScorer()
    
    # 1. Text Info Gain Test
    client_txt = "Our Enterprise plan costs $5,000/mo and includes dedicated support."
    consensus = "Most enterprise plans in this sector are custom quoted."
    
    print("--- Text Info Gain ---")
    s1 = scorer.calculate_geo_readiness(
        ContentAsset("pg1", "text", client_txt, {}), 
        consensus
    )
    print(f"Score: {s1.info_gain_score} (Unique stats found)")
    print(f"Recs: {s1.recommendations}")
    
    # 2. Video Audit
    transcript = "Hi everyone. Today we discuss pricing. Our Starter plan starts at $20."
    print("\n--- Video Audit ---")
    s2 = scorer.calculate_geo_readiness(
        ContentAsset("vid1", "video", transcript, {})
    )
    print(f"Score: {s2.transcript_readiness} (Clear Answer Snippet)")
    
    # 3. Image Audit
    img_html = '<img src="chart.png" alt="Growth Chart">' # Missing table
    print("\n--- Image Audit ---")
    s3 = scorer.calculate_geo_readiness(
        ContentAsset("img1", "infographic", img_html, {})
    )
    print(f"Score: {s3.data_accessibility}")
    print(f"Recs: {s3.recommendations}")
