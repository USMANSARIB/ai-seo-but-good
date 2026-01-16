-- Phase 5: Attribution Bridge SQL Logic
-- 
-- Links 'Scan Visibility Events' (from your dashboard) to 'Web Traffic' (from GA4/Segment)
-- to solve the "Dark Funnel" of AI Attribution.

-- 1. Create a consolidated Visibility Event Table (The "Source")
-- In reality, this comes from your 'scan_results' + 'mentions' tables
CREATE OR REPLACE VIEW view_ai_visibility_events AS
SELECT 
    m.id as mention_id,
    sr.model_name,
    p.query_text as prompt_query,
    sr.created_at as visibility_timestamp,
    m.sentiment_score,
    -- Simulating geo-region if scans were run from proxies
    'US-East' as region_code 
FROM mentions m
JOIN scan_results sr ON m.scan_result_id = sr.id
JOIN prompts p ON sr.prompt_id = p.id
WHERE m.sentiment_score > 0.7  -- Only count positive visibility as valid signal
AND m.extracted_name = 'MyBrand'; -- Filter for your brand

-- 2. Create a Web Session Table (The "Target")
-- In reality, this is ingested from Segment/GA4
CREATE TABLE IF NOT EXISTS web_sessions (
    session_id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255),
    session_start_timestamp TIMESTAMP,
    referrer_source VARCHAR(255),
    geo_region VARCHAR(50),
    landing_page VARCHAR(255),
    converted BOOLEAN DEFAULT FALSE
);

-- 3. THE ATTRIBUTION QUERY (Signal Correlation)
-- "Find me all Direct traffic sessions that started within 5 minutes 
--  of a positive AI Mention in the same region."

SELECT 
    ws.session_id,
    ws.session_start_timestamp,
    ve.model_name as attributed_ai_model,
    ve.prompt_query,
    ve.visibility_timestamp,
    
    -- Calculate Time Delta (in seconds)
    EXTRACT(EPOCH FROM (ws.session_start_timestamp - ve.visibility_timestamp)) as time_delta_seconds,
    
    -- Correlation Score (Decays with time)
    -- If < 60s: Score 1.0. If 300s: Score 0.5.
    CASE 
        WHEN EXTRACT(EPOCH FROM (ws.session_start_timestamp - ve.visibility_timestamp)) < 60 THEN 1.0
        ELSE GREATEST(0, 1.0 - (EXTRACT(EPOCH FROM (ws.session_start_timestamp - ve.visibility_timestamp)) / 600.0))
    END as correlation_confidence,
    
    ws.converted as resulted_in_conversion

FROM web_sessions ws
JOIN view_ai_visibility_events ve 
    ON ws.geo_region = ve.region_code -- Geo Match
    AND ws.session_start_timestamp >= ve.visibility_timestamp -- Causality (Scan match came first)
    AND ws.session_start_timestamp <= ve.visibility_timestamp + INTERVAL '5 minutes' -- Temporal Window

WHERE 
    (ws.referrer_source IS NULL OR ws.referrer_source = '') -- Only attribute "Dark/Direct" traffic
    AND ve.sentiment_score > 0.8 -- High confidence only

ORDER BY ws.session_start_timestamp DESC;
