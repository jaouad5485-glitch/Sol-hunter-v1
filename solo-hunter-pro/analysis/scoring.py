"""
Weighted scoring engine for token evaluation in Solo Hunter Pro.
Calculates a 'Hunter Score' based on on-chain data and detection source.
"""

import logging
from typing import Dict, Any

logger = logging.getLogger("ScoringEngine")

# Default Weights (Configurable)
WEIGHTS = {
    "liquidity": 0.4,
    "holder_count": 0.3,
    "source_reliability": 0.2,
    "social_engagement": 0.1
}

def score_token(data: Dict[str, Any]) -> float:
    """
    Calculates a score between 0 and 100 for a detected token.
    
    Expected data schema:
    {
        "liquidity_usd": float,
        "holders": int,
        "source": str,  # 'telegram', 'dex_screener', 'birdeye'
        "is_verified_social": bool
    }
    """
    logger.info(f"📊 Calculating Hunter Score for token...")

    score_breakdown = {}
    
    # 1. Liquidity Scoring (0-100)
    # Thresholds: <1k = 0, 10k = 50, >50k = 100
    liq = data.get("liquidity_usd", 0)
    liq_score = min(100, (liq / 50000) * 100) if liq > 1000 else 0
    score_breakdown["liquidity"] = liq_score * WEIGHTS["liquidity"]

    # 2. Holder Count (0-100)
    # Thresholds: <50 = 0, 500 = 70, >1000 = 100
    holders = data.get("holders", 0)
    holder_score = min(100, (holders / 1000) * 100) if holders > 50 else 0
    score_breakdown["holders"] = holder_score * WEIGHTS["holder_count"]

    # 3. Source Reliability
    source_map = {
        "telegram": 80,      # Alpha channels
        "dex_screener": 60, # Public listings
        "birdeye": 70,      # Aggregator
        "unknown": 40
    }
    src_raw = source_map.get(data.get("source", "unknown"), 40)
    score_breakdown["source"] = src_raw * WEIGHTS["source_reliability"]

    # 4. Social Bonus
    social_score = 100 if data.get("is_verified_social") else 30
    score_breakdown["social"] = social_score * WEIGHTS["social_engagement"]

    total_score = sum(score_breakdown.values())

    # Log Breakdown
    logger.info(
        f"Score Breakdown: "
        f"Liq({score_breakdown['liquidity']:.1f}) + "
        f"Holders({score_breakdown['holders']:.1f}) + "
        f"Source({score_breakdown['source']:.1f}) + "
        f"Social({score_breakdown['social']:.1f}) = "
        f"TOTAL: {total_score:.2f}"
    )

    return total_score
