/**
 * ZMQ Bridge for Python.
 * Listens to the Rust broadcast and triggers the orchestrator.
 */

import zmq
import asyncio
import json
import logging
from typing import Callable

logger = logging.getLogger("RustBridge")

class RustSignalBridge:
    def __init__(self, on_signal: Callable):
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.SUB)
        self.socket.connect("tcp://127.0.0.1:5555")
        self.socket.setsockopt_string(zmq.SUBSCRIBE, "")
        self.on_signal = on_signal
        self.running = False

    async def listen(self):
        self.running = True
        logger.info("⚡ ZMQ Bridge listening for Rust Shredstream signals...")
        
        while self.running:
            try:
                # Use non-blocking zmq check or run_in_executor
                loop = asyncio.get_event_loop()
                raw_msg = await loop.run_in_executor(None, self.socket.recv_string)
                data = json.loads(raw_msg)
                
                logger.info(f"🔥 FAST-PATH SIGNAL: {data['mint']} | Program: {data.get('program_id', 'Unknown')}")
                
                if self.on_signal:
                    await self.on_signal(data['mint'])
            
            except Exception as e:
                logger.error(f"Bridge Error: {str(e)}")
                await asyncio.sleep(1)

    def stop(self):
        self.running = False
        self.socket.close()
        self.context.term()
