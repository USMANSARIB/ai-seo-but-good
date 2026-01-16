# Prompt Optimization Plan: "Shopper Intent" Strategy

## Objective
Shift the prompt generation strategy from "Analyst/Researcher" (formal, structured) to "Real-World Shopper" (natural, direct, high-intent). 
The goal is to mimic how actual potential customers query AI models when making purchase decisions.

## Problem with Current Prompts
- **Too Formal**: "Comprehensive review of..." vs "is X good?"
- **Too Broad**: "Key features of..." vs "does X have dark mode?"
- **Low Authenticity**: Real users don't ask for "citations" or "tables" usually; they ask for opinions and facts directly.

## Optimization Strategy

### 1. Shift to Natural Language
Reliece structured commands with natural questions.

| Old (Analyst) | New (Shopper) |
|---------------|---------------|
| "Comprehensive review of {brand}..." | "honest review of {brand}" |
| "{brand} vs {competitor} comparison table" | "{brand} vs {competitor} which is better" |
| "Key features of {brand}..." | "what can I do with {brand}?" |

### 2. Introduce "Shopping" Categories

We will introduce specific categories that map to the buyer's journey:

#### A. Discovery & "Best Of" (Top of Funnel)
*   "best {product_category} 2024"
*   "cheap {product_category} for students"
*   "top rated {product_category}"

#### B. Direct Evaluation (Middle of Funnel)
*   "{brand_name} pricing"
*   "is {brand_name} free?"
*   "{brand_name} free trial"
*   "cancel {brand_name} subscription" (Risk assessment)

#### C. Comparison (The "Battle")
*   "{brand_name} or {competitor_name}?"
*   "{brand_name} vs {competitor_name} reddit"
*   "why is {brand_name} better than {competitor_name}"

#### D. Validation & Trust (Bottom of Funnel)
*   "is {brand_name} legit"
*   "{brand_name} scam"
*   "{brand_name} customer service reviews"
*   "{brand_name} promo code"

## Implementation Plan

1.  **Update `PromptGenerator.DEFAULT_TEMPLATES`**: Replace academic templates with the new "Shopper" set.
2.  **Diversify Syntax**: Mix short keywords ("{brand} pricing") with natural questions ("how much is {brand}?").
3.  **Add "Reddit/Forum" Modifiers**: AI models often cite Reddit; explicitly asking for "reddit opinion" triggers this high-trust path.
