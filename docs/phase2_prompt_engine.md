# Phase 2: Prompt Intelligence Engine - Documentation

## Overview
The Prompt Intelligence Engine generates buyer-intent prompts for AI model scanning. It uses templates and controlled permutation logic to create focused, high-intent queries without prompt explosion.

## Components

### 1. Prompt Generator (`app/services/prompt_generator.py`)
Core service that generates prompts from templates.

**Key Classes:**
- `PromptTemplate`: Template definition with category, industry, region
- `GeneratedPrompt`: Final prompt ready for execution
- `PromptGenerator`: Main generation logic

**Methods:**
- `generate_prompts()`: Full generation (50-200 prompts)
- `generate_minimal_set()`: Quick testing set (~20 prompts)

### 2. API Endpoints

**POST `/prompts/generate`**
Generate full prompt set for a brand.

Request:
```json
{
  "brand_name": "HubSpot",
  "product_category": "CRM",
  "competitors": ["Salesforce", "Zoho"],
  "industry": "general",
  "regions": ["global"],
  "max_prompts": 200
}
```

Response:
```json
{
  "prompts": [
    {
      "id": "uuid",
      "query_text": "Best CRM",
      "category": "best_x",
      "industry": "general",
      "region": "global",
      "weight": 1.0
    }
  ],
  "total_count": 50,
  "brand_name": "HubSpot",
  "product_category": "CRM"
}
```

**POST `/prompts/generate/minimal`**
Generate minimal set for testing.

Query Parameters:
- `brand_name`: Brand to track
- `product_category`: What they make
- `competitors`: List of competitor names

## Template Categories

| Category | Example | Weight |
|----------|---------|--------|
| `best_x` | "Best CRM" | 1.0 |
| `alternatives` | "HubSpot alternatives" | 1.0 |
| `for_teams` | "CRM for remote teams" | 0.7 |
| `comparison` | "HubSpot vs Salesforce" | 0.9 |
| `use_case` | "Best CRM for startups" | 0.8 |
| `regional` | "Best CRM in India" | 0.6 |

## Design Principles

### 1. Controlled Explosion
- Target: 50-200 prompts per brand
- Avoid combinatorial explosion
- Prioritize by weight

### 2. Buyer Intent Focus
- Only high-intent queries
- No research/informational prompts
- Commercial investigation stage

### 3. Deterministic & Versioned
- Same input = same output
- Templates versioned in DB
- Reproducible scans

## Testing

Run unit tests:
```bash
cd backend
python -m pytest tests/test_prompt_generator.py -v
```

All 9 tests passing ✅

## Usage Example

```python
from app.services.prompt_generator import PromptGenerator

generator = PromptGenerator()

prompts = generator.generate_prompts(
    brand_name="HubSpot",
    product_category="CRM",
    competitors=["Salesforce", "Zoho"],
    max_prompts=50
)

# Output: 50 prioritized prompts ready for scanning
for p in prompts[:5]:
    print(f"[{p.category}] {p.query_text}")
```

## Integration Points

**Next Phase (Phase 3): Playwright Observation Layer**
- Will consume these prompts
- Execute against AI model UIs
- Capture responses

**Database Storage:**
- Prompts stored in `prompts` table
- Linked to organization and scan jobs
- Versioned for historical comparison

## Success Criteria

- [x] Generate 50-200 prompts per brand
- [x] Support all defined categories
- [x] Competitor expansion working
- [x] Weight-based prioritization
- [x] No duplicate prompts
- [x] Unit tests passing
- [x] API endpoints functional

## Known Limitations (MVP)

1. **No ML-based generation**: Templates only (upgradable later)
2. **Limited persona modeling**: Simple variations, not deep personas
3. **No funnel-stage modeling**: All buyer-intent assumed
4. **Max 3 competitors**: To avoid explosion

These are deliberate MVP constraints. Can be upgraded post-validation.
