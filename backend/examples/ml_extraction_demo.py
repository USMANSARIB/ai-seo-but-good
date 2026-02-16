"""
Example: ML Extraction with LLM Verification

Demonstrates the full V8 extraction pipeline:
1. spaCy NER brand detection
2. DistilBERT sentiment analysis
3. BART recommendation classification
4. DeepSeek R1 verification
"""

import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.app.services.extraction_engine_v2 import MLExtractionEngine
from backend.app.services.llm_verifier import verify_with_llm


def example_basic_extraction():
    """Example 1: Basic ML extraction without verification"""
    print("=" * 60)
    print("Example 1: Basic ML Extraction")
    print("=" * 60)
    
    response_text = """
    For small teams looking for a CRM, I'd recommend HubSpot or Zoho CRM.
    HubSpot offers excellent marketing automation and a generous free tier,
    making it ideal for startups. Zoho is more affordable at $14/user/month
    and provides good value. Salesforce is powerful but may be overkill for
    small teams due to complexity and cost.
    """
    
    engine = MLExtractionEngine(
        custom_brands=["HubSpot", "Zoho", "Salesforce"],
        use_llm_verification=False
    )
    
    results = engine.extract(
        response_text,
        target_brand="HubSpot",
        competitor_brands=["Zoho", "Salesforce"]
    )
    
    print(f"\nFound {len(results)} brand mentions:\n")
    
    for result in results:
        print(f"  {result.rank}. {result.brand_name}")
        print(f"     Sentiment: {result.sentiment_score:.2f}")
        print(f"     Strength: {result.recommendation_strength}")
        print(f"     Recommended: {result.is_recommended}")
        print(f"     Confidence: {result.confidence:.2f}")
        if result.comparative_framing:
            print(f"     ⚠️  Comparative: {result.comparative_framing}")
        print()


def example_with_verification():
    """Example 2: ML extraction with LLM verification"""
    print("=" * 60)
    print("Example 2: ML Extraction + LLM Verification")
    print("=" * 60)
    
    # Check for API key
    if not os.getenv("DEEPSEEK_API_KEY"):
        print("\n⚠️  DEEPSEEK_API_KEY not set. Skipping verification example.")
        print("   Set it with: export DEEPSEEK_API_KEY=your-key-here\n")
        return
    
    response_text = """
    While HubSpot is decent for small teams, Salesforce is exceptional for
    enterprises. HubSpot's free tier is attractive, but Salesforce offers
    superior customization and scalability. For budget-conscious teams,
    Zoho CRM provides good value at a lower price point.
    """
    
    engine = MLExtractionEngine(
        custom_brands=["HubSpot", "Zoho", "Salesforce"],
        use_llm_verification=True  # Enable verification
    )
    
    results = engine.extract(
        response_text,
        target_brand="HubSpot",
        competitor_brands=["Salesforce", "Zoho"]
    )
    
    print(f"\nFound {len(results)} brand mentions:\n")
    
    for result in results:
        status_icon = {
            "verified": "✅",
            "uncertain": "⚠️",
            "conflicting": "❌"
        }.get(result.verification_status, "❓")
        
        print(f"  {result.rank}. {result.brand_name} {status_icon}")
        print(f"     Sentiment: {result.sentiment_score:.2f}")
        print(f"     Strength: {result.recommendation_strength}")
        print(f"     Confidence: {result.confidence:.2f}")
        print(f"     Verification: {result.verification_status}")
        if result.comparative_framing:
            print(f"     ⚠️  Comparative: {result.comparative_framing}")
        print()


def example_comparative_detection():
    """Example 3: Comparative framing detection"""
    print("=" * 60)
    print("Example 3: Comparative Framing Detection")
    print("=" * 60)
    
    test_cases = [
        "HubSpot is good but Salesforce is better for enterprises.",
        "While HubSpot is decent, Salesforce is superior in customization.",
        "HubSpot is great but Salesforce is exceptional.",
        "HubSpot is the best CRM for small teams."  # No comparative
    ]
    
    engine = MLExtractionEngine(
        custom_brands=["HubSpot", "Salesforce"]
    )
    
    for i, text in enumerate(test_cases, 1):
        print(f"\nTest {i}: {text[:50]}...")
        results = engine.extract(text, target_brand="HubSpot", competitor_brands=["Salesforce"])
        
        for result in results:
            if result.comparative_framing:
                print(f"  ✅ Detected: {result.comparative_framing}")
            else:
                print(f"  ❌ No comparative framing")


def example_confidence_scoring():
    """Example 4: Confidence scoring"""
    print("=" * 60)
    print("Example 4: Confidence Scoring")
    print("=" * 60)
    
    test_cases = [
        ("I highly recommend HubSpot. It's the best choice.", "High confidence"),
        ("HubSpot is decent but Salesforce is better.", "Low confidence (comparative)"),
        ("HubSpot is a CRM.", "Medium confidence (neutral)")
    ]
    
    engine = MLExtractionEngine(custom_brands=["HubSpot", "Salesforce"])
    
    for text, expected in test_cases:
        print(f"\nText: {text}")
        print(f"Expected: {expected}")
        
        results = engine.extract(text, target_brand="HubSpot", competitor_brands=["Salesforce"])
        
        if results:
            result = results[0]
            print(f"Actual confidence: {result.confidence:.2f}")
            print(f"Sentiment: {result.sentiment_score:.2f}")
            print(f"Strength: {result.recommendation_strength}")


def example_api_format():
    """Example 5: API-compatible output format"""
    print("=" * 60)
    print("Example 5: API-Compatible Output")
    print("=" * 60)
    
    from backend.app.services.extraction_engine_v2 import extract_with_ml
    
    response_text = "For small teams, I'd recommend HubSpot or Zoho CRM."
    
    result = extract_with_ml(
        response_text,
        target_brand="HubSpot",
        competitors=["Zoho", "Salesforce"],
        use_verification=False
    )
    
    print("\nAPI Response:")
    print(f"  Method: {result['extraction_method']}")
    print(f"  Overall Confidence: {result['overall_confidence']:.2f}")
    print(f"  Brands Found: {len(result['brands'])}")
    print("\nBrand Details:")
    
    import json
    print(json.dumps(result, indent=2))


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("ML Extraction Engine V2 - Examples")
    print("=" * 60 + "\n")
    
    try:
        # Example 1: Basic extraction
        example_basic_extraction()
        
        # Example 2: With verification (requires API key)
        example_with_verification()
        
        # Example 3: Comparative detection
        example_comparative_detection()
        
        # Example 4: Confidence scoring
        example_confidence_scoring()
        
        # Example 5: API format
        example_api_format()
        
        print("\n" + "=" * 60)
        print("✅ All examples completed successfully!")
        print("=" * 60 + "\n")
        
    except ImportError as e:
        print(f"\n❌ Missing dependencies: {e}")
        print("\nInstall with:")
        print("  pip install -r backend/requirements.txt")
        print("  python -m spacy download en_core_web_sm")
        print()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
