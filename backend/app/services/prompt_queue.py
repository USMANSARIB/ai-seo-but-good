import json
import logging
import os
from typing import List, Dict, Any, Optional
import redis
import fakeredis

logger = logging.getLogger(__name__)

class PromptQueue:
    """
    Manages the Redis Priority Queue (ZSET) for AI Scans.
    Also acts as 'Short-Term Memory' for raw crawl data.
    """
    QUEUE_KEY = "prompt_queue"
    CACHE_PREFIX = "crawl_cache:"

    
    def __init__(self, use_fake: bool = False):
        redis_url = os.getenv("REDIS_URL")
        
        if use_fake or not redis_url:
            self.redis = fakeredis.FakeStrictRedis(decode_responses=True)
            logger.warning("[PromptQueue] Using FakeRedis (In-Memory)")
        else:
            try:
                self.redis = redis.from_url(redis_url, decode_responses=True)
                self.redis.ping()
                logger.info(f"[PromptQueue] Connected to Redis at {redis_url}")
            except Exception as e:
                logger.error(f"[PromptQueue] Redis Connection Failed: {e}. Falling back to FakeRedis.")
                self.redis = fakeredis.FakeStrictRedis(decode_responses=True)

    def cache_crawl_data(self, url: str, content: str, ttl: int = 3600):
        """Cache raw crawl data for Strategy Generation step"""
        key = f"{self.CACHE_PREFIX}{url}"
        self.redis.setex(key, ttl, content)
        logger.info(f"[PromptQueue] Cached crawl data for {url} ({len(content)} chars)")

    def get_crawl_data(self, url: str) -> Optional[str]:
        """Retrieve raw crawl data"""
        key = f"{self.CACHE_PREFIX}{url}"
        return self.redis.get(key)
    
    def push_behaviors(self, behaviors: List[Dict[str, Any]], ttl_seconds: int = 7200):
        """
        Pushes a list of behaviors to the ZSET.
        Score = Priority Score (0.0 - 1.0)
        Value = JSON string of behavior
        """
        pipeline = self.redis.pipeline()
        
        # clear old queue if starting fresh strategy? 
        # Usually Strategy resets the queue for a specific organization/scan.
        # For simplicity, we flush the key here or assume user wants to append.
        # Let's flush for now to ensure fresh strategy.
        pipeline.delete(self.QUEUE_KEY)
        
        for b in behaviors:
            score = b.get("priority_score", 0.5)
            # Redis ZADD expects mapping {member: score}
            member = json.dumps(b)
            pipeline.zadd(self.QUEUE_KEY, {member: score})
            
        # Set TTL
        pipeline.expire(self.QUEUE_KEY, ttl_seconds)
        
        pipeline.execute()
        logger.info(f"[PromptQueue] Pushed {len(behaviors)} items to ZSET '{self.QUEUE_KEY}' (TTL: {ttl_seconds}s)")

    def fetch_next(self, n: int = 5) -> List[Dict[str, Any]]:
        """
        Implements the Tiered Pop Logic based on N.
        """
        results = []
        
        if n <= 20:
            # Get purely Highest Priority
            # ZREVRANGE to get highest scores first
            members = self.redis.zrevrange(self.QUEUE_KEY, 0, n - 1)
            results = [json.loads(m) for m in members]
            
        else:
            # Complex Tiered Logic (Example: 70 High, 50 Medium, 30 Low)
            # Calculated ratios based on N
            # High (0.8-1.0): 50%
            # Medium (0.4-0.79): 30%
            # Low (0.0-0.39): 20%
            
            count_high = int(n * 0.5)
            count_med = int(n * 0.3)
            count_low = n - count_high - count_med
            
            # Helper to fetch by score range
            def fetch_range(min_s, max_s, count):
                # zrevrangebyscore is deprecated in some clients but standard in Redis
                # strict redis: zrevrangebyscore(name, max, min, start=None, num=None)
                return self.redis.zrevrangebyscore(self.QUEUE_KEY, max_s, min_s, start=0, num=count)

            high_m = fetch_range(0.8, 1.0, count_high)
            med_m = fetch_range(0.4, 0.79, count_med)
            low_m = fetch_range(0.0, 0.39, count_low)
            
            # Combine and deduplicate if necessary (unlikely with distinct logic)
            all_members = high_m + med_m + low_m
            
            # If we didn't get enough (e.g. queue has mostly lows), fill from top
            if len(all_members) < n:
                remaining = n - len(all_members)
                # Just grab top remaining that aren't in our list? 
                # For simplicity, fallback to simple top-N if tiered fails to fill
                # Or just accept what we have.
                pass
                
            results = [json.loads(m) for m in all_members]

        # In a real worker, we might ZREM (pop) these items so they aren't processed twice.
        # But this method is 'fetch_next', implies popping?
        # User said "ZPOPMIN (or ZPOPMAX)..."
        # So we should POP them.
        
        # Pop logic:
        # Since we fetched them by ranges, we should remove them.
        if results:
            pipeline = self.redis.pipeline()
            for item in results:
                 pipeline.zrem(self.QUEUE_KEY, json.dumps(item))
            pipeline.execute()
            
        return results

    def get_count(self) -> int:
        return self.redis.zcard(self.QUEUE_KEY)
