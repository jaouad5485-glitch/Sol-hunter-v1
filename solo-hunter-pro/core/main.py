"""
Core module for the Solo Hunter Pro sniper bot.
Contains the main orchestrator and async lifecycle management.
"""

import asyncio
import logging
from typing import List
from config.config import settings
from sources.telegram_listener import TelegramListener
from sources.solana_listener import SolanaListener
from analysis.engine import TokenAnalyzer
from execution.executor import TradeExecutor
from data.store import ErrorLogger

logger = logging.getLogger("SoloHunterCore")

class BotOrchestrator:
    """
    Main controller for the bot's lifecycle.
    Coordinates between sources, analysis, and execution.
    """
    def __init__(self):
        self.running = False
        self.analyzer = TokenAnalyzer()
        self.executor = TradeExecutor()
        self.error_logger = ErrorLogger()
        
    async def process_token(self, mint_address: str):
        """Callback for when a token is detected by any source."""
        try:
            logger.info(f"🚀 Processing token: {mint_address}")
            
            # 1. Run Analysis
            valid = await self.analyzer.run_checks(mint_address)
            
            if valid:
                logger.info(f"✅ Token {mint_address} passed security checks. Executing trade...")
                # 2. Execute Trade
                await self.executor.snipe(mint_address, amount=0.1) # Amount from config
            else:
                logger.warning(f"❌ Token {mint_address} failed security checks. Skipping.")

        except Exception as e:
            msg = f"CRITICAL FAILURE during token processing for {mint_address}: {str(e)}"
            logger.error(msg)
            self.error_logger.log_error("BotOrchestrator", str(e), {"mint": mint_address})

    async def start(self):
        """Initializes all modules and starts the event loop."""
        self.running = True
        logger.info("Starting Solo Hunter Pro Orchestrator...")
        
        # Initialize listeners
        tg_channels = ['@SolanaAlpha', '@DexScreenerCalls'] # Example
        self.tg_listener = TelegramListener(channels=tg_channels, on_token_detected=self.process_token)
        self.sol_listener = SolanaListener(on_token_detected=self.process_token)
        
        # Run listeners concurrently
        await asyncio.gather(
            self.tg_listener.start(),
            self.sol_listener.listen_for_new_tokens()
        )

    async def stop(self):
        """Gracefully shuts down the bot."""
        self.running = False
        logger.info("Shutting down...")

if __name__ == "__main__":
    orchestrator = BotOrchestrator()
    try:
        asyncio.run(orchestrator.start())
    except KeyboardInterrupt:
        asyncio.run(orchestrator.stop())
