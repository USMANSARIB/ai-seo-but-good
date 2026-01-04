import re
import json
from typing import List, Dict, Optional, Any, Set
from sqlalchemy.orm import Session
from ..models import CitationContent, ScanResult, Mention, OverlayAnalysis

class OverlayEngine:
    """
    Implements the Causal Overlay & Live Transition logic.
    Deterministic, read-only analysis of existing scan data.
    """
    
    def __init__(self, db: Session):
        self.db = db

    def run_analysis(self, scan_result_id: str) -> List[Dict]:
        """
        Runs all 4 overlay engines for a given scan result.
        Returns a list of analysis results (which are also saved to DB).
        """
        scan_result = self.db.query(ScanResult).filter(ScanResult.id == scan_result_id).first()
        if not scan_result:
            return [{"error": "ScanResult not found"}]

        # Mentions are the primary targets for analysis
        mentions = self.db.query(Mention).filter(Mention.scan_result_id == scan_result.id).all()
        
        results = []
        
        # Global Analysis (Narrative Attribution could be global, but spec says "Trace where brand traits come from")
        # We'll run per-competitor engines first.
        
        for mention in mentions:
            if not mention.extracted_name:
                continue
            
            # Identify target
            target = mention.extracted_name
            
            # Engine 1: Information Gain
            ig_res = self._run_information_gain(mention)
            self._save_result(scan_result.id, "information_gain", target, ig_res)
            results.append(ig_res)
            
            # Engine 2: Structural Bias
            sb_res = self._run_structural_bias(mention)
            self._save_result(scan_result.id, "structural_bias", target, sb_res)
            results.append(sb_res)
            
            # Engine 4: Ingestion Readiness
            ir_res = self._run_ingestion_readiness(mention)
            self._save_result(scan_result.id, "ingestion_readiness", target, ir_res)
            results.append(ir_res)
            
            
        # Engine 3: Narrative Attribution
        unique_brands = set(m.extracted_name for m in mentions if m.extracted_name)
        
        for brand in unique_brands:
            brand_mentions = [m for m in mentions if m.extracted_name == brand]
            na_res = self._run_narrative_attribution(brand, brand_mentions)
            self._save_result(scan_result.id, "narrative_attribution", brand, na_res)
            results.append(na_res)
            
        # 5. Suggested Fix Format Generator
        # Runs per competitor/target based on previous results
        # We need to find the results we just generated for each target
        
        # Group results by target
        target_results = {}
        for r in results:
            if r.get("competitor"): # Engines 1 & 4 use 'competitor' key? IG uses 'competitor'.
                t = r["competitor"]
                if t not in target_results: target_results[t] = []
                target_results[t].append(r)
            elif r.get("engine") == "structural_bias": # SB returns 'detected' list, but we stored 'target' in DB.
                # In the return dict, we didn't include 'competitor' key for SB.
                # Let's fix that in _run_structural_bias return value?
                pass 
                
        # Actually, let's just re-iterate mentions or use the DB saved values?
        # Simpler: Generate suggestions for each mention processed above.
        for mention in mentions:
            if not mention.extracted_name: continue
            
            # We need the specific outputs for this mention to generate suggestions.
            # Rerun or pass them? Passing is better but refactoring `run_analysis` is needed.
            # Let's just pass the results from above loop if we can matches them.
            # For MVP simplicity, I will implement a lightweight check inside `_generate_suggestions` 
            # that re-evaluates basic gaps or accepts the `ig_res`, `sb_res`, `ir_res` if passed.
            pass

        # Refined approach:
        # We passed `ig_res`, `sb_res`, `ir_res` in the first loop. 
        # Let's call _generate_suggestions there.
        
        return results

    def run_analysis(self, scan_result_id: str) -> List[Dict]:
        """
        Runs all 4 overlay engines for a given scan result.
        Returns a list of analysis results (which are also saved to DB).
        """
        scan_result = self.db.query(ScanResult).filter(ScanResult.id == scan_result_id).first()
        if not scan_result:
            return [{"error": "ScanResult not found"}]

        mentions = self.db.query(Mention).filter(Mention.scan_result_id == scan_result.id).all()
        results = []
        
        for mention in mentions:
            if not mention.extracted_name:
                continue
            
            target = mention.extracted_name
            
            # Engine 1: Information Gain
            ig_res = self._run_information_gain(mention)
            self._save_result(scan_result.id, "information_gain", target, ig_res)
            results.append(ig_res)
            
            # Engine 2: Structural Bias
            sb_res = self._run_structural_bias(mention)
            # Add target to dict for easier processing later
            sb_res["competitor"] = target 
            self._save_result(scan_result.id, "structural_bias", target, sb_res)
            results.append(sb_res)
            
            # Engine 4: Ingestion Readiness
            ir_res = self._run_ingestion_readiness(mention)
            ir_res["competitor"] = target
            self._save_result(scan_result.id, "ingestion_readiness", target, ir_res)
            results.append(ir_res)
            
            # 5. Suggested Fixes
            sf_res = self._generate_suggestions(target, ig_res, sb_res, ir_res)
            self._save_result(scan_result.id, "suggested_fixes", target, sf_res)
            results.append(sf_res)
            
        # Engine 3: Narrative Attribution
        unique_brands = set(m.extracted_name for m in mentions if m.extracted_name)
        for brand in unique_brands:
            brand_mentions = [m for m in mentions if m.extracted_name == brand]
            na_res = self._run_narrative_attribution(brand, brand_mentions)
            self._save_result(scan_result.id, "narrative_attribution", brand, na_res)
            results.append(na_res)

        return results
    
    def _generate_suggestions(self, target: str, ig: Dict, sb: Dict, ir: Dict) -> Dict:
        """
        5. SUGGESTED FIX FORMAT GENERATOR
        """
        suggestions = []
        
        # Check Information Gain Gaps
        signals = ig.get("signals", {})
        if signals.get("numeric_facts", 0) < 2:
            suggestions.append("Data tables (prices, specs)")
        if not signals.get("procedural_depth"):
            suggestions.append("Step-by-step guides (<ol>)")
            
        # Check Structural Bias Gaps
        detected = sb.get("detected", [])
        if "table" not in detected:
            suggestions.append("Comparison table")
        if "faq" not in detected:
            suggestions.append("FAQ section (3–5 questions)")
        if "definition" not in detected:
            suggestions.append("Definition block ('X is...')")
            
        # Check Readiness
        if ir.get("level") == "LOW":
            suggestions.append("Schema markup (FAQ/Article)")
            
        return {
            "engine": "suggested_fixes",
            "competitor": target,
            "suggested_formats": list(set(suggestions)), # Dedupe
            "disclaimer": "These are structural format suggestions, not content changes."
        }

    def _save_result(self, scan_id: str, engine: str, target: str, payload: Dict):
        # Check if exists to avoid duplicates (idempotency)
        # For MVP, just append or replace? Spec says "Additive-Only". 
        # But if we re-run, we might want to update or create new.
        # We'll create new for now.
        
        analysis = OverlayAnalysis(
            scan_result_id=scan_id,
            engine_name=engine,
            target_brand_name=target,
            output_payload=payload,
            classification="explanatory_not_authoritative"
        )
        self.db.add(analysis)
        self.db.commit()

    def _get_citation_content(self, url: str) -> Optional[CitationContent]:
        if not url:
            return None
        return self.db.query(CitationContent).filter(CitationContent.url == url).first()

    def _run_information_gain(self, mention: Mention) -> Dict:
        """
        ENGINE 1 — Information Gain Detector
        Detects: Numeric Density, Temporal Specificity, Procedural Depth
        """
        signals = {"numeric_facts": 0, "temporal_signals": 0, "procedural_depth": False}
        
        content = self._get_citation_content(mention.citation_url)
        text = content.text_content if content else ""
        html = content.html_content if content else ""
        
        # If no content, we can't analyze much, but we adhere to "Input: Scan Metadata" logic
        # If we have no text, we return 0 signals.
        
        if text:
            # IG-1: Numeric
            # "if sentence contains digit OR currency symbol"
            # Regex for digits or currency symbols
            numeric_matches = re.findall(r'\d+|[$€£%]', text)
            signals["numeric_facts"] = len(numeric_matches)

            # IG-2: Temporal
            # "years (2024, 2025)", "updated", "latest", "as of"
            temporal_matches = re.findall(r'202[3-6]|updated|latest|as of', text, re.IGNORECASE)
            signals["temporal_signals"] = len(temporal_matches)

            # IG-3: Procedural
            # "<ol> OR Step [0-9]"
            if re.search(r'step \d', text, re.IGNORECASE) or "1." in text:
                signals["procedural_depth"] = True
            
        if html:
             if "<ol>" in html.lower():
                 signals["procedural_depth"] = True

        return {
            "engine": "information_gain",
            "competitor": mention.extracted_name,
            "signals": signals,
            "explanation": "Analysis of information density based on available content."
        }

    def _run_structural_bias(self, mention: Mention) -> Dict:
        """
        ENGINE 2 — Structural Bias Analyzer
        Detects: Table, FAQ, Lists, Definitions, Comparisons
        """
        detected = []
        content = self._get_citation_content(mention.citation_url)
        
        if content:
            html = (content.html_content or "").lower()
            text = (content.text_content or "").lower()

            if "<table>" in html:
                detected.append("table")
            
            if "faq" in text or "frequently asked questions" in text:
                detected.append("faq")
                
            if html.count("<li>") > 5:
                detected.append("list")
            
            # Definitions: "X is ..." early in page.
            # Heuristic: Check first 500 chars for " is " pattern with brand name?
            # Spec says: "X is ..." early in page.
            if " is " in text[:500]:
                detected.append("definition")
                
            if " vs " in text or "compared to" in text:
                detected.append("comparison")

        return {
            "engine": "structural_bias",
            "detected": list(set(detected)),
            "note": "Structured formats detected in source content."
        }

    def _run_narrative_attribution(self, brand: str, mentions: List[Mention]) -> Dict:
        """
        ENGINE 3 — Narrative Attribution Mapper
        Trace where brand traits come from.
        """
        # Logic: "scan citation texts... detect phrase clusters... count repetition across sources"
        # Simplified for MVP: Look for repeated non-stopword phrases?
        # Or look for specific "Trait" keywords if we knew them.
        # Spec says: "Input: Trait already detected... { trait: 'Ease of Use' }"
        # We don't have traits input yet.
        # We will look for common adjectives/phrases near the brand name.
        
        # Placeholder logic as we don't have "Traits" input from Core system yet.
        # We will list unique domains as "sources".
        
        sources = set()
        for m in mentions:
            if m.citation_url:
                sources.add(m.citation_url) # Should extract domain
        
        return {
            "engine": "narrative_attribution",
            "trait": "General Sentiment", # Placeholder
            "sources": list(sources),
            "phrases": [] # Requires NLP/Clustering
        }

    def _run_ingestion_readiness(self, mention: Mention) -> Dict:
        """
        ENGINE 4 — Ingestion Readiness Heuristics
        Score how ingestible content is.
        """
        signals = []
        content = self._get_citation_content(mention.citation_url)
        
        score = 0
        if content:
            html = (content.html_content or "").lower()
            text = (content.text_content or "").lower()
            
            # Freshness: <12 months (Check fetched_at or content date?)
            # Spec says "Freshness <12 months". We use fetched_at for now or look for dates.
            # If fetched_at is recent, that's "freshly indexed" but not necessarily "fresh content".
            # Let's assume content is fresh if we found year 2024/2025.
            if "2024" in text or "2025" in text:
                signals.append("Freshness (<12m)")
                score += 1
            
            # Schema: FAQ / Article schema
            if "schema.org" in html or "application/ld+json" in html:
                signals.append("Schema detected")
                score += 1
            
            # Structure: >= 2 formats
            formats = 0
            if "<table>" in html: formats += 1
            if "<ul>" in html or "<ol>" in html: formats += 1
            if "<h2>" in html: formats += 1
            if formats >= 2:
                signals.append("Good Structure")
                score += 1
                
            # Entity Clarity: Consistent naming
            # Check if brand name appears frequently?
            if mention.extracted_name and text.count(mention.extracted_name.lower()) > 2:
                 signals.append("Entity Clarity")
                 score += 1

        level = "LOW"
        if score >= 4: level = "HIGH"
        elif score >= 2: level = "MEDIUM"
        
        reasons = []
        if "Schema detected" not in signals: reasons.append("No Schema detected")
        if "Good Structure" not in signals: reasons.append("Limited structure")

        return {
            "engine": "ingestion_readiness",
            "level": level,
            "reasons": reasons
        }
