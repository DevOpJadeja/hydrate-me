"""
Persistence layer for Hydrate Me skill using SQLite.
Stores user preferences: reminder frequency and time window.
"""

import sqlite3
import os
from typing import Optional, Dict, Any
from datetime import datetime


class UserPreferences:
    """Manages user preferences storage using SQLite."""

    def __init__(self, db_path: str = "/tmp/hydrate_me.db"):
        """
        Initialize the database connection.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize the database schema if it doesn't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id TEXT PRIMARY KEY,
                frequency INTEGER DEFAULT 60,
                start_time TEXT DEFAULT '08:00',
                end_time TEXT DEFAULT '20:00',
                reminders_active BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def get_user_settings(self, user_id: str) -> Dict[str, Any]:
        """
        Retrieve user settings from database.

        Args:
            user_id: Alexa user ID

        Returns:
            Dictionary with user settings
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT frequency, start_time, end_time, reminders_active
            FROM user_settings
            WHERE user_id = ?
        """, (user_id,))

        result = cursor.fetchone()
        conn.close()

        if result:
            return {
                'frequency': result[0],
                'start_time': result[1],
                'end_time': result[2],
                'reminders_active': bool(result[3])
            }
        else:
            # Return default settings
            return {
                'frequency': 60,
                'start_time': '08:00',
                'end_time': '20:00',
                'reminders_active': False
            }

    def save_user_settings(self, user_id: str, settings: Dict[str, Any]) -> bool:
        """
        Save or update user settings.

        Args:
            user_id: Alexa user ID
            settings: Dictionary with settings to save

        Returns:
            True if successful
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get current settings
        current = self.get_user_settings(user_id)

        # Merge with new settings
        frequency = settings.get('frequency', current['frequency'])
        start_time = settings.get('start_time', current['start_time'])
        end_time = settings.get('end_time', current['end_time'])
        reminders_active = settings.get('reminders_active', current['reminders_active'])

        cursor.execute("""
            INSERT OR REPLACE INTO user_settings
            (user_id, frequency, start_time, end_time, reminders_active, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, frequency, start_time, end_time,
              1 if reminders_active else 0, datetime.now()))

        conn.commit()
        conn.close()

        return True

    def update_frequency(self, user_id: str, frequency: int) -> bool:
        """
        Update reminder frequency for user.

        Args:
            user_id: Alexa user ID
            frequency: Reminder frequency in minutes (45, 60, 75, or 90)

        Returns:
            True if successful
        """
        if frequency not in [45, 60, 75, 90]:
            return False

        settings = {'frequency': frequency}
        return self.save_user_settings(user_id, settings)

    def update_time_window(self, user_id: str, start_time: str, end_time: str) -> bool:
        """
        Update reminder time window for user.

        Args:
            user_id: Alexa user ID
            start_time: Start time in HH:MM format
            end_time: End time in HH:MM format

        Returns:
            True if successful
        """
        settings = {
            'start_time': start_time,
            'end_time': end_time
        }
        return self.save_user_settings(user_id, settings)

    def set_reminders_active(self, user_id: str, active: bool) -> bool:
        """
        Enable or disable reminders for user.

        Args:
            user_id: Alexa user ID
            active: True to enable, False to disable

        Returns:
            True if successful
        """
        settings = {'reminders_active': active}
        return self.save_user_settings(user_id, settings)

    def delete_user_data(self, user_id: str) -> bool:
        """
        Delete all data for a user.

        Args:
            user_id: Alexa user ID

        Returns:
            True if successful
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM user_settings WHERE user_id = ?", (user_id,))

        conn.commit()
        conn.close()

        return True
