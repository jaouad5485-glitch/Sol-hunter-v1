"""
Telegram listener module for Solo Hunter Pro.
Uses Telethon to monitor specific alpha channels and scrape Solana contract addresses.
"""

import re
import logging
from telethon import TelegramClient, events
from typing import List, Set, Callable
from config.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("TelegramListener")

# Solana Mint Address Regex (Base58, 32-44 characters)
SOL_ADDR_REGEX = r'[1-9A-HJ-NP-Za-km-z]{32,44}'

class TelegramListener:
    """
    Asynchronous listener for Telegram channels.
    """
    def __init__(self, channels: List[str], on_token_detected: Callable):
        self.api_id = settings.TELEGRAM_API_ID
        self.api_hash = settings.TELEGRAM_API_HASH
        self.channels = channels
        self.on_token_detected = on_token_detected
        self.seen_tokens: Set[str] = set()
        
        self.client = TelegramClient('solo_hunter_session', self.api_id, self.api_hash)

    async def start(self):
        """Initializes the Telegram client and starts listening."""
        logger.info(f"Starting Telegram listener on {len(self.channels)} channels...")
        
        @self.client.on(events.NewMessage(chats=self.channels))
        async def handler(event):
            message_text = event.message.message
            if not message_text:
                return

            logger.info(f"New message from {event.chat_id}: {message_text[:50]}...")
            
            # Extract potential addresses
            addresses = re.findall(SOL_ADDR_REGEX, message_text)
            
            for addr in addresses:
                if addr not in self.seen_tokens:
                    logger.info(f"🎯 NEW TOKEN DETECTED: {addr}")
                    self.seen_tokens.add(addr)
                    
                    # Offload to processing engine
                    if self.on_token_detected:
                        await self.on_token_detected(addr)
                else:
                    logger.debug(f"Duplicate token ignored: {addr}")

        await self.client.start()
        logger.info("Telegram client online and connected.")
        await self.client.run_until_disconnected()

# Example usage:
# async def my_callback(addr): print(f"Processing {addr}")
# listener = TelegramListener(channels=['@SolanaAlphaAlpha'], on_token_detected=my_callback)
# await listener.start()
