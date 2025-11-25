"""
Reminder manager for Hydrate Me skill.
Handles creation and management of Alexa reminders.
"""

from datetime import datetime, timedelta, timezone
from typing import List, Optional, Dict, Any
from ask_sdk_model.services.reminder_management import (
    ReminderRequest, Trigger, TriggerType, AlertInfo, SpokenInfo,
    SpokenText, PushNotification, PushNotificationStatus
)


class ReminderManager:
    """Manages Alexa reminders for hydration."""

    def __init__(self, reminder_service):
        """
        Initialize reminder manager.

        Args:
            reminder_service: Alexa reminder management service client
        """
        self.reminder_service = reminder_service

    def create_reminder(self, reminder_text: str, scheduled_time: datetime) -> Optional[str]:
        """
        Create a single Alexa reminder.

        Args:
            reminder_text: Text for the reminder
            scheduled_time: When to trigger the reminder

        Returns:
            Reminder ID if successful, None otherwise
        """
        try:
            trigger = Trigger(
                object_type=TriggerType.SCHEDULED_ABSOLUTE,
                scheduled_time=scheduled_time.isoformat()
            )

            alert_info = AlertInfo(
                spoken_info=SpokenInfo(
                    content=[SpokenText(
                        locale='en-US',
                        text=reminder_text
                    )]
                )
            )

            push_notification = PushNotification(
                status=PushNotificationStatus.ENABLED
            )

            reminder_request = ReminderRequest(
                request_time=datetime.now(timezone.utc).isoformat(),
                trigger=trigger,
                alert_info=alert_info,
                push_notification=push_notification
            )

            response = self.reminder_service.create_reminder(reminder_request)
            return response.alert_token
        except Exception as e:
            print(f"Error creating reminder: {e}")
            return None

    def delete_reminder(self, reminder_id: str) -> bool:
        """
        Delete a specific reminder.

        Args:
            reminder_id: Alert token of the reminder to delete

        Returns:
            True if successful
        """
        try:
            self.reminder_service.delete_reminder(reminder_id)
            return True
        except Exception as e:
            print(f"Error deleting reminder: {e}")
            return False

    def get_all_reminders(self) -> List[Dict[str, Any]]:
        """
        Get all reminders for the user.

        Returns:
            List of reminder dictionaries
        """
        try:
            response = self.reminder_service.get_reminders()
            return response.alerts if response.alerts else []
        except Exception as e:
            print(f"Error getting reminders: {e}")
            return []

    def delete_all_reminders(self) -> int:
        """
        Delete all reminders for the user.

        Returns:
            Number of reminders deleted
        """
        deleted_count = 0
        reminders = self.get_all_reminders()

        for reminder in reminders:
            if hasattr(reminder, 'alert_token'):
                if self.delete_reminder(reminder.alert_token):
                    deleted_count += 1

        return deleted_count

    def create_hydration_reminders(self, frequency_minutes: int, start_time: str,
                                   end_time: str, quote: str) -> List[str]:
        """
        Create multiple hydration reminders for the day.

        Args:
            frequency_minutes: Minutes between reminders (45, 60, 75, or 90)
            start_time: Start time in HH:MM format
            end_time: End time in HH:MM format
            quote: Motivational quote to include

        Returns:
            List of reminder IDs created
        """
        reminder_ids = []

        # Parse start and end times
        try:
            start_hour, start_min = map(int, start_time.split(':'))
            end_hour, end_min = map(int, end_time.split(':'))
        except (ValueError, IndexError):
            return reminder_ids

        # Get current date
        now = datetime.now(timezone.utc)
        today = now.date()

        # Calculate first reminder time
        current_time = datetime(
            today.year, today.month, today.day,
            start_hour, start_min, tzinfo=timezone.utc
        )

        end_datetime = datetime(
            today.year, today.month, today.day,
            end_hour, end_min, tzinfo=timezone.utc
        )

        # If end time is before start time, it's next day
        if end_datetime <= current_time:
            end_datetime += timedelta(days=1)

        # If start time has passed for today, start from next occurrence
        if current_time < now:
            # Calculate next reminder time based on frequency
            time_diff = (now - current_time).total_seconds() / 60
            intervals_passed = int(time_diff / frequency_minutes) + 1
            current_time += timedelta(minutes=intervals_passed * frequency_minutes)

        # Create reminders
        reminder_text = f"{quote} Time to hydrate! Remember to drink water."

        while current_time <= end_datetime:
            # Don't create reminders more than 7 days in the future (Alexa limitation)
            if (current_time - now).days < 7:
                reminder_id = self.create_reminder(reminder_text, current_time)
                if reminder_id:
                    reminder_ids.append(reminder_id)

            current_time += timedelta(minutes=frequency_minutes)

        return reminder_ids

    def schedule_recurring_reminders(self, frequency_minutes: int, start_time: str,
                                    end_time: str, quotes_manager) -> List[str]:
        """
        Schedule recurring reminders for multiple days.

        Args:
            frequency_minutes: Minutes between reminders
            start_time: Start time in HH:MM format
            end_time: End time in HH:MM format
            quotes_manager: QuotesManager instance for random quotes

        Returns:
            List of all reminder IDs created
        """
        all_reminder_ids = []

        # Create reminders for the next 7 days (max allowed by Alexa)
        for day_offset in range(7):
            quote = quotes_manager.get_random_quote()

            # Parse times
            try:
                start_hour, start_min = map(int, start_time.split(':'))
                end_hour, end_min = map(int, end_time.split(':'))
            except (ValueError, IndexError):
                continue

            now = datetime.now(timezone.utc)
            target_date = (now + timedelta(days=day_offset)).date()

            current_time = datetime(
                target_date.year, target_date.month, target_date.day,
                start_hour, start_min, tzinfo=timezone.utc
            )

            end_datetime = datetime(
                target_date.year, target_date.month, target_date.day,
                end_hour, end_min, tzinfo=timezone.utc
            )

            # If end time is before start time, it's next day
            if end_datetime <= current_time:
                end_datetime += timedelta(days=1)

            # Skip past reminders for today
            if day_offset == 0 and current_time < now:
                time_diff = (now - current_time).total_seconds() / 60
                intervals_passed = int(time_diff / frequency_minutes) + 1
                current_time += timedelta(minutes=intervals_passed * frequency_minutes)

            # Create reminders for this day
            reminder_text = f"{quote} Time to hydrate! Remember to drink water."

            while current_time <= end_datetime:
                reminder_id = self.create_reminder(reminder_text, current_time)
                if reminder_id:
                    all_reminder_ids.append(reminder_id)

                current_time += timedelta(minutes=frequency_minutes)

        return all_reminder_ids
