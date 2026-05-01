"""
Low-latency Solana RPC client for Solo Hunter Pro.
Features: Async support, multi-endpoint fallback, retry logic, and latency profiling.
"""

import time
import asyncio
import logging
import aiohttp
from typing import List, Dict, Any, Optional
from config.config import settings

logger = logging.getLogger("SolanaClient")

class SolanaRPCClient:
    """
    Asynchronous RPC client with fallback and performance monitoring.
    """
    def __init__(self, endpoints: Optional[List[str]] = None):
        # Default to settings if none provided
        self.endpoints = endpoints or [settings.RPC_URL]
        self.jito_endpoint = settings.SHREDSTREAM_RPC
        self.timeout = aiohttp.ClientTimeout(total=5) # 5s limit
        self.session: Optional[aiohttp.ClientSession] = None

    async def get_session(self) -> aiohttp.ClientSession:
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self.session

    async def call(self, method: str, params: List[Any], max_retries: int = 3) -> Dict[str, Any]:
        """
        Executes an RPC call with fallback and retry logic.
        """
        session = await self.get_session()
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params
        }

        for attempt in range(max_retries):
            for url in self.endpoints:
                start_time = time.perf_counter()
                try:
                    async with session.post(url, json=payload) as response:
                        latency = (time.perf_counter() - start_time) * 1000
                        
                        if response.status == 200:
                            data = await response.json()
                            logger.info(f"RPC {method} success | Latency: {latency:.2f}ms | Endpoint: {url}")
                            return data
                        else:
                            logger.warn(f"RPC Error {response.status} on {url} (Attempt {attempt+1})")
                
                except Exception as e:
                    latency = (time.perf_counter() - start_time) * 1000
                    logger.error(f"RPC Failure | Latency: {latency:.2f}ms | Error: {str(e)}")

            # Exponential backoff before next full retry cycle
            await asyncio.sleep(0.5 * (attempt + 1))

        raise Exception(f"Failed to execute RPC call {method} after {max_retries} retries.")

    async def send_jito_bundle(self, transactions: List[str]):
        """
        Specialized method for sending Jito bundles via Shredstream.
        """
        if not self.jito_endpoint:
            logger.error("Jito endpoint not configured.")
            return

        session = await self.get_session()
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "sendBundle",
            "params": [transactions]
        }

        logger.info(f"🚀 Submitting Jito Bundle with {len(transactions)} txs...")
        async with session.post(self.jito_endpoint, json=payload) as response:
            return await response.json()

    async def close(self):
        if self.session:
            await self.session.close()
