"""
Quotes manager for Hydrate Me skill.
Loads and randomly selects health/hydration quotes from local file.
"""

import json
import random
import os
from typing import List


class QuotesManager:
    """Manages loading and selection of motivational quotes."""

    def __init__(self, quotes_file: str = None):
        """
        Initialize the quotes manager.

        Args:
            quotes_file: Path to quotes JSON file
        """
        if quotes_file is None:
            # Default to quotes.json in the same directory as lambda_function.py
            current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            quotes_file = os.path.join(current_dir, 'quotes.json')

        self.quotes_file = quotes_file
        self.quotes: List[str] = []
        self._load_quotes()

    def _load_quotes(self):
        """Load quotes from JSON file."""
        try:
            with open(self.quotes_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.quotes = data.get('quotes', [])

            if not self.quotes:
                # Fallback quotes if file is empty or not found
                self.quotes = [
                    "Water is life's matter and matrix. Stay hydrated!",
                    "Your body is 60% water. Don't let it run dry!",
                    "Hydration is the foundation of good health.",
                    "Fun fact: Your brain is 75% water. Keep it hydrated!",
                    "A hydrated body is a happy body."
                ]
        except FileNotFoundError:
            # Use fallback quotes
            self.quotes = [
                "Water is life's matter and matrix. Stay hydrated!",
                "Your body is 60% water. Don't let it run dry!",
                "Hydration is the foundation of good health.",
                "Fun fact: Your brain is 75% water. Keep it hydrated!",
                "A hydrated body is a happy body."
            ]
        except json.JSONDecodeError:
            # Use fallback quotes
            self.quotes = [
                "Water is life's matter and matrix. Stay hydrated!",
                "Your body is 60% water. Don't let it run dry!",
                "Hydration is the foundation of good health.",
                "Fun fact: Your brain is 75% water. Keep it hydrated!",
                "A hydrated body is a happy body."
            ]

    def get_random_quote(self) -> str:
        """
        Get a random quote from the collection.

        Returns:
            A random health/hydration quote
        """
        if not self.quotes:
            return "Remember to drink water and stay hydrated!"

        return random.choice(self.quotes)

    def get_quote_count(self) -> int:
        """
        Get the total number of quotes available.

        Returns:
            Number of quotes in collection
        """
        return len(self.quotes)
