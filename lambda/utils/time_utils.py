"""
Time utilities for Hydrate Me skill.
Handles time parsing, sunrise/sunset calculations, and time window logic.
"""

from datetime import datetime, timedelta, timezone
from typing import Tuple, Optional
import math
import re


class TimeUtils:
    """Utilities for time parsing and calculations."""

    @staticmethod
    def parse_alexa_time(alexa_time: str) -> Optional[str]:
        """
        Parse Alexa TIME slot value to HH:MM format.

        Args:
            alexa_time: Time string from Alexa (e.g., "08:00", "20:30")

        Returns:
            Time in HH:MM format or None if invalid
        """
        if not alexa_time:
            return None

        try:
            # Alexa TIME format is typically HH:MM
            if ':' in alexa_time:
                parts = alexa_time.split(':')
                hour = int(parts[0])
                minute = int(parts[1]) if len(parts) > 1 else 0

                # Validate
                if 0 <= hour <= 23 and 0 <= minute <= 59:
                    return f"{hour:02d}:{minute:02d}"
            else:
                # Try to parse as just hour
                hour = int(alexa_time)
                if 0 <= hour <= 23:
                    return f"{hour:02d}:00"
        except (ValueError, IndexError):
            pass

        return None

    @staticmethod
    def time_to_minutes(time_str: str) -> int:
        """
        Convert HH:MM time to minutes since midnight.

        Args:
            time_str: Time in HH:MM format

        Returns:
            Minutes since midnight
        """
        try:
            parts = time_str.split(':')
            hours = int(parts[0])
            minutes = int(parts[1])
            return hours * 60 + minutes
        except (ValueError, IndexError):
            return 0

    @staticmethod
    def minutes_to_time(minutes: int) -> str:
        """
        Convert minutes since midnight to HH:MM format.

        Args:
            minutes: Minutes since midnight

        Returns:
            Time in HH:MM format
        """
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours:02d}:{mins:02d}"

    @staticmethod
    def calculate_sunrise_sunset(latitude: float, longitude: float,
                                  date: datetime = None) -> Tuple[str, str]:
        """
        Calculate sunrise and sunset times for a given location.
        Uses simplified algorithm for reasonable accuracy.

        Args:
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            date: Date for calculation (defaults to today)

        Returns:
            Tuple of (sunrise_time, sunset_time) in HH:MM format
        """
        if date is None:
            date = datetime.now()

        # Day of year
        day_of_year = date.timetuple().tm_yday

        # Simplified sunrise/sunset calculation
        # This is based on the sunrise equation

        # Latitude in radians
        lat_rad = math.radians(latitude)

        # Declination angle
        declination = math.radians(23.45 * math.sin(math.radians(
            (360 / 365) * (day_of_year - 81)
        )))

        # Hour angle
        try:
            cos_hour_angle = -math.tan(lat_rad) * math.tan(declination)

            # Check if sun rises/sets (doesn't in polar regions on some days)
            if cos_hour_angle > 1:
                # Polar night - sun doesn't rise
                return "08:00", "20:00"
            elif cos_hour_angle < -1:
                # Polar day - sun doesn't set
                return "04:00", "23:59"

            hour_angle = math.degrees(math.acos(cos_hour_angle))

            # Calculate sunrise and sunset in UTC
            sunrise_utc = 12 - (hour_angle / 15)
            sunset_utc = 12 + (hour_angle / 15)

            # Adjust for longitude (approximate timezone)
            timezone_offset = longitude / 15

            sunrise_local = sunrise_utc + timezone_offset
            sunset_local = sunset_utc + timezone_offset

            # Normalize to 24-hour format
            sunrise_local = sunrise_local % 24
            sunset_local = sunset_local % 24

            # Convert to HH:MM
            sunrise_hour = int(sunrise_local)
            sunrise_min = int((sunrise_local - sunrise_hour) * 60)
            sunset_hour = int(sunset_local)
            sunset_min = int((sunset_local - sunset_hour) * 60)

            sunrise_str = f"{sunrise_hour:02d}:{sunrise_min:02d}"
            sunset_str = f"{sunset_hour:02d}:{sunset_min:02d}"

            return sunrise_str, sunset_str

        except (ValueError, ZeroDivisionError):
            # Fallback to default times
            return "08:00", "20:00"

    @staticmethod
    def is_within_time_window(current_time: str, start_time: str,
                               end_time: str) -> bool:
        """
        Check if current time is within the specified window.

        Args:
            current_time: Current time in HH:MM format
            start_time: Window start time in HH:MM format
            end_time: Window end time in HH:MM format

        Returns:
            True if within window
        """
        current_mins = TimeUtils.time_to_minutes(current_time)
        start_mins = TimeUtils.time_to_minutes(start_time)
        end_mins = TimeUtils.time_to_minutes(end_time)

        # Handle overnight windows (e.g., 22:00 to 06:00)
        if start_mins <= end_mins:
            return start_mins <= current_mins <= end_mins
        else:
            return current_mins >= start_mins or current_mins <= end_mins

    @staticmethod
    def format_time_for_speech(time_str: str) -> str:
        """
        Format time for natural speech output.

        Args:
            time_str: Time in HH:MM format

        Returns:
            Time formatted for speech (e.g., "8 AM", "2:30 PM")
        """
        try:
            parts = time_str.split(':')
            hour = int(parts[0])
            minute = int(parts[1])

            # Convert to 12-hour format
            period = "AM" if hour < 12 else "PM"
            display_hour = hour if hour <= 12 else hour - 12
            if display_hour == 0:
                display_hour = 12

            if minute == 0:
                return f"{display_hour} {period}"
            else:
                return f"{display_hour}:{minute:02d} {period}"
        except (ValueError, IndexError):
            return time_str

    @staticmethod
    def validate_time_window(start_time: str, end_time: str) -> bool:
        """
        Validate that a time window is reasonable.

        Args:
            start_time: Start time in HH:MM format
            end_time: End time in HH:MM format

        Returns:
            True if valid
        """
        try:
            start_mins = TimeUtils.time_to_minutes(start_time)
            end_mins = TimeUtils.time_to_minutes(end_time)

            # Check that times are different
            if start_mins == end_mins:
                return False

            # Both should be valid times
            if start_mins < 0 or start_mins >= 1440:
                return False
            if end_mins < 0 or end_mins >= 1440:
                return False

            return True
        except:
            return False
