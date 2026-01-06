# Revenue Attribution - Implementation Report
**Feature:** Revenue Attribution & ROI Tracking  
**Version:** V5  
**Date:** 2026-01-06  
**Status:** ✅ **MVP IMPLEMENTED** (Mock Connectors)

---

## Overview

The Revenue Attribution module solves the primary challenge of GEO (Generative Engine Optimization): **Proving Value**. It correlates AI visibility (SoM) with downstream business metrics to answer: *"How much revenue did our #1 ranking in ChatGPT generate?"*

### attribution Pillars

| Method | Description | Implementation Status |
| :--- | :--- | :--- |
| **1. Hidden Journey** | Correlates direct traffic spikes with scan timestamps. | ✅ Implemented |
| **2. Referral UTMs** | Tracks clicks on citations (e.g., Perplexity/Gemini). | ✅ Implemented |
| **3. Lead Source** | Matches "AI" mentions in CRM "Heard About Us" fields. | ✅ Implemented |
| **4. Halo Effect** | Correlates SoM trends with branded search volume. | ✅ Implemented (Mocked) |

---

## Architecture

### Services
*   `backend/app/services/attribution/connectors.py`:  
    *   **GA4Connector**: Connects to Google Analytics 4 (Mocked).
    *   **CRMConnector**: Connects to HubSpot/Salesforce (Mocked).
*   `backend/app/services/attribution/engine.py`:  
    *   **AttributionEngine**: Core logic combining SoM data with external metrics.

### API Endpoint
*   `GET /attribution/report`
    *   **Input**: None (Uses DB state)
    *   **Output**: Full attribution report JSON

---

## Example Output

```json
{
  "summary": {
    "total_attributed_revenue": 116000,
    "total_pipeline_generated": 236000,
    "ai_referral_traffic": 84,
    "attribution_score": 78
  },
  "hidden_journey": {
    "detected_spikes": 3,
    "matches": [
      {
        "scan_id": 12,
        "traffic_spike_time": "2026-01-06T07:00:00",
        "estimated_visitors": 118
      }
    ]
  },
  "referrals": {
    "sources": [
      {"source": "perplexity", "sessions": 59}
    ]
  },
  "leads": {
    "total_leads": 8,
    "details": [
      {"company": "Mock Co 0", "source": "Perplexity", "value": 5000}
    ]
  }
}
```

---

## Next Steps (V6+)
1.  **Real Connectors**: Replace mock classes with `google-analytics-data` and `hubspot-api-client` libraries.
2.  **Auth Integration**: Add OAuth flow for GA4 and CRM connection.
3.  **Frontend**: Build the "revenue" dashboard tab to visualize this data.

---

**Status:** Ready for frontend integration.
