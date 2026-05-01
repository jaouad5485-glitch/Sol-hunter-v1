"""
Data source modules for listening to the Solana blockchain.
Includes RPC listeners, websocket subscribers, and third-party API integrators.
"""

import asyncio
import logging
from typing import Callable, Optional

logger = logging.getLogger("SolanaOnChainListener")

class SolanaListener:
    """
    Listens for new pool creations on-chain via Websocket.
    (Simulated for architecture template)
    """
    def __init__(self, on_token_detected: Optional[Callable] = None):
        self.on_token_detected = on_token_detected
        self.running = False

    async def listen_for_new_tokens(self):
        """
        Websocket simulation to 'detect' new tokens on Raydium/Orca.
        """
        self.running = True
        logger.info("📡 Starting Solana On-Chain listener (Websocket)...")
        
        while self.running:
            # Simulate waiting for an event
            await asyncio.sleep(15) 
            
            # Mock event data
            mock_mint = "SOLO_OnChain_Detected_" + str(asyncio.get_event_loop().time())[:5]
            logger.info(f"✨ ON-CHAIN DETECTED: {mock_mint}")
            
            if self.on_token_detected:
                await self.on_token_detected(mock_mint)

    async def stop(self):
        self.running = False
        logger.info("Solana listener stopped.")
