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
from data.store import ErrorLogger

logger = logging.getLogger("SolanaClient")

class SolanaRPCClient:
    """
    Asynchronous RPC client with fallback and performance monitoring.
    """
    def __init__(self, endpoints: Optional[List[str]] = None):
        # Default to settings if none provided
        self.endpoints = endpoints or [settings.RPC_URL, "https://solana-mainnet.g.alchemy.com/v2/your-key"] # Backup example
        self.jito_endpoint = settings.SHREDSTREAM_RPC
        self.timeout = aiohttp.ClientTimeout(total=5) # 5s limit
        self.session: Optional[aiohttp.ClientSession] = None
        self.error_logger = ErrorLogger()
        self.current_endpoint_index = 0

    async def get_session(self) -> aiohttp.ClientSession:
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self.session

    async def call(self, method: str, params: List[Any], max_retries: int = 5) -> Dict[str, Any]:
        """
        Executes an RPC call with Exponential Backoff and endpoint rotation.
        """
        session = await self.get_session()
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params
        }

        for attempt in range(max_retries):
            # Rotate endpoint on each retry iteration
            url = self.endpoints[self.current_endpoint_index % len(self.endpoints)]
            start_time = time.perf_counter()
            
            try:
                async with session.post(url, json=payload) as response:
                    latency = (time.perf_counter() - start_time) * 1000
                    
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"RPC {method} success | Latency: {latency:.2f}ms | Endpoint: {url}")
                        return data
                    
                    # Handle specific rate limiting / service errors
                    error_msg = f"RPC {response.status}: {await response.text()}"
                    logger.warning(f"⚠️ {error_msg} on {url} (Attempt {attempt+1})")
                    
                    # Log to persistence for Gemini
                    self.error_logger.log_error("SolanaClient", error_msg, {"url": url, "method": method})

            except Exception as e:
                latency = (time.perf_counter() - start_time) * 1000
                logger.error(f"❌ RPC Connection Failure | Error: {str(e)}")
                self.error_logger.log_error("SolanaClient", str(e), {"url": url, "method": method})

            # Failover logic: switch to next endpoint
            self.current_endpoint_index += 1
            
            # Exponential Backoff: 2^attempt * 0.5s (0.5, 1, 2, 4, 8s)
            sleep_time = (2 ** attempt) * 0.5
            logger.info(f"Retrying with backoff: {sleep_time}s...")
            await asyncio.sleep(sleep_time)

        raise Exception(f"Failed to execute RPC call {method} after {max_retries} retries across all endpoints.")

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
