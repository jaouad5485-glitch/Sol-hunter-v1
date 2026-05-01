/**
 * AI Performance Analyzer for Solo Hunter Pro.
 * Integrates with Google Gemini to analyze trade sessions.
 */

import os
import json
import logging
from google.generativeai import GenerativeModel
import google.generativeai as genai

logger = logging.getLogger("GeminiAnalyzer")

class SessionAnalyzer:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

    async def analyze_session(self, logs_path: str):
        """
        Reads execution logs and asks Gemini for optimization advice.
        """
        if not self.model:
            logger.warning("Gemini API key missing. Skipping AI analysis.")
            return

        try:
            with open(logs_path, 'r') as f:
                logs = f.read()

            prompt = (
                "You are an expert Solana HFT quant. Analyze these trade logs from my sniper bot. "
                "Identify: 1. Success rate vs latency. 2. Any 'Sandwich' attacks we got hit by. "
                "3. Recommendation for adjusting Jito tips. "
                f"Logs: {logs[:5000]}" # Truncate for prompt limits
            )

            response = self.model.generate_content(prompt)
            return response.text

        except Exception as e:
            logger.error(f"AI Analysis failed: {e}")
            return "Analysis Unavailable."
