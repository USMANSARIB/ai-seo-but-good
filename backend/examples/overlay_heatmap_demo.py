"""
Overlay Engine Upgrade: Citation Heatmap Demo

Demonstrates Causal Intelligence:
Tracing AI claims back to specific text blocks on competitor websites.

Scenario:
AI says "HubSpot has better reporting [1]."
We find the exact paragraph in the source that triggered this.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.app.services.citation_manager import CitationManager

# Mock Data
AI_RESPONSE = """
HubSpot is generally considered the best CRM for scaling startups due to its ease of use and powerful free tier [1].
However, Salesforce offers more customization for enterprise needs [2].
Zoho CRM is a strong budget alternative with extensive automation features [3].
"""

SOURCE_URLS = [
    "https://review-site.com/best-crm",
    "https://tech-blog.com/salesforce-vs-hubspot",
    "https://zoho-reviews.com/features"
]

# Mock HTML Content (Simulating fetch)
MOCK_HTML_CONTENT = {
    "https://review-site.com/best-crm": """
    <html><body>
        <h1>Top 10 CRMs</h1>
        <p>We tested 50 CRMs.</p>
        <div class="review">
            <h3>HubSpot</h3>
            <p>HubSpot is our top pick for startups. It scales beautifully from free to enterprise.</p>
            <p><strong>Verdict:</strong> Best for scaling startups due to ease of use. The free tier is generous.</p>
        </div>
    </body></html>
    """,
    "https://tech-blog.com/salesforce-vs-hubspot": """
    <html><body>
        <p>Salesforce is the industry standard.</p>
        <blockquote>
            Salesforce offers unparalleled customization for complex enterprise workflows, though it has a steep learning curve.
        </blockquote>
    </body></html>
    """,
    "https://zoho-reviews.com/features": """
    <html><body>
        <ul>
            <li>Zoho CRM is highly affordable.</li>
            <li>It includes extensive automation features even in lower tiers.</li>
            <li>Great for budget-conscious teams.</li>
        </ul>
    </body></html>
    """
}

class MockCitationManager(CitationManager):
    """Override fetch to use mock data"""
    def _fetch_url(self, url: str) -> str:
        print(f"  Fetching {url}...")
        return MOCK_HTML_CONTENT.get(url, "")

def run_demo():
    print("="*60)
    print("Overlay Engine: Citation Heatmap Demo")
    print("Causal Intelligence: Linking AI claims to Source Text")
    print("="*60)
    
    manager = MockCitationManager()
    
    print(f"\nAI Response:\n{AI_RESPONSE.strip()}\n")
    
    print("\n🔍 Analyzing Citations & Sources...")
    matches = manager.process_response(AI_RESPONSE, SOURCE_URLS)
    
    print("\n" + "="*60)
    print(f"🔥 CITATION HEATMAP ({len(matches)} Matches Found)")
    print("="*60)
    
    for i, match in enumerate(matches, 1):
        print(f"\nMatch #{i}")
        print(f"  Citation: {match.citation_id}")
        print(f"  AI Claim: \"{match.ai_context.strip()}\"")
        print(f"  Source URL: {match.url}")
        print("-" * 40)
        print(f"  🎯 TRIGGER TEXT FOUND (Score: {match.match_score:.2f}):")
        print(f"  [{match.html_element}] \"{match.source_text_block}\"")
        
        # Actionable Insight
        if match.match_score > 0.6:
            print(f"  ✅ STRONG CAUSAL LINK (High confidence this block drove the citation)")
        else:
            print(f"  ⚠️ WEAK LINK (AI likely summarized or halluncinated)")
            
    print("\n" + "="*60)
    print("💡 Strategic Value for Customer:")
    print("1. Identify which competitor content blocks are winning AI citations.")
    print("2. 'Steal' the winning structure (e.g. if tables win, build tables).")
    print("3. Prove ROI: 'We optimized your Pricing Page and now it drives citation [2].'")
    print("="*60)

if __name__ == "__main__":
    run_demo()
