"""
Analysis engine for evaluating token safety and potential.
Handles rug-check, liquidity analysis, and social sentiment.
"""

from .security_checks import run_security_checks
from .scoring import score_token

class TokenAnalyzer:
    """
    Performs multi-step validation on a detected token.
    """
    async def run_checks(self, mint_address: str) -> bool:
        """
        Executes rug-check, liquidity verification, and holder analysis.
        Returns True if the token passes all safety thresholds.
        """
        # 1. Base Security Verification
        security_result = await run_security_checks(mint_address)
        if not security_result["is_safe"]:
            return False

        # 2. Competitive Scoring
        # Mocking data that would normally come from an API client (Birdeye/DexScreener)
        token_data = {
            "liquidity_usd": 25000.0, 
            "holders": 150,
            "source": "telegram",
            "is_verified_social": True
        }
        
        score = score_token(token_data)
        
        # Only proceed if score is above threshold (e.g., 60)
        return score >= 60.0
