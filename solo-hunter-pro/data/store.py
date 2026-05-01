"""
Data storage and persistence.
Handles logging trade history and persisting temporary state.
"""

import json
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("DataStore")

class DataStore:
    """
    Interface for persistence. Logs trade history to local JSON.
    """
    def __init__(self, log_dir: str = "logs"):
        self.log_path = Path(log_dir)
        self.log_path.mkdir(exist_ok=True)
        self.trades_file = self.log_path / "trade_history.json"

    def log_trade(self, trade_data: dict):
        """
        Persists trade outcome for future analysis.
        """
        timestamp = datetime.now().isoformat()
        entry = {
            "timestamp": timestamp,
            **trade_data
        }
        
        try:
            history = []
            if self.trades_file.exists():
                with open(self.trades_file, 'r') as f:
                    history = json.load(f)
            
            history.append(entry)
            
            with open(self.trades_file, 'w') as f:
                json.dump(history, f, indent=4)
                
            logger.info(f"💾 Trade logged to {self.trades_file}")
        except Exception as e:
            logger.error(f"Failed to log trade: {str(e)}")
