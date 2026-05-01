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

class ErrorLogger:
    """
    Dedicated logger with persistence to errors.log for Gemini analysis.
    """
    def __init__(self, log_dir: str = "logs"):
        self.log_path = Path(log_dir)
        self.log_path.mkdir(exist_ok=True)
        self.error_file = self.log_path / "errors.log"

    def log_error(self, module: str, error: str, context: dict = None):
        """
        Logs a structured error entry with timestamp.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "timestamp": timestamp,
            "module": module,
            "error": error,
            "context": context or {}
        }
        
        try:
            with open(self.error_file, 'a') as f:
                f.write(json.dumps(entry) + "\n")
            logger.debug(f"Error logged in {self.error_file}")
        except Exception as e:
            print(f"FAILED TO WRITE TO ERRORS.LOG: {e}")
