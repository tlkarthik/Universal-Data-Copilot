"""
Token tracking and cost calculation for OpenAI API calls
"""
import tiktoken
from typing import Dict, Any

class TokenTracker:
    def __init__(self):
        self.encoding = tiktoken.encoding_for_model("gpt-4")

        # GPT-4o pricing (per 1M tokens as of 2026)
        self.PROMPT_COST = 0.005   # $5 per 1M tokens
        self.COMPLETION_COST = 0.015  # $15 per 1M tokens

    def count_tokens(self, text: str) -> int:
        """Count tokens in a text string"""
        if not text:
            return 0
        return len(self.encoding.encode(text))

    def calculate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Calculate cost in USD for token usage"""
        prompt_cost = (prompt_tokens / 1_000_000) * self.PROMPT_COST
        completion_cost = (completion_tokens / 1_000_000) * self.COMPLETION_COST
        return prompt_cost + completion_cost

    def track_query(self, query_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Track tokens and cost for a query

        Args:
            query_data: Dict with 'prompt' and 'completion' keys

        Returns:
            Dict with token counts and cost
        """
        # Count tokens
        prompt_tokens = self.count_tokens(query_data.get('prompt', ''))
        completion_tokens = self.count_tokens(query_data.get('completion', ''))
        total_tokens = prompt_tokens + completion_tokens

        # Calculate cost
        cost = self.calculate_cost(prompt_tokens, completion_tokens)

        return {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "cost_usd": round(cost, 6),
            "model": "gpt-4o"
        }

# Global instance
token_tracker = TokenTracker()
