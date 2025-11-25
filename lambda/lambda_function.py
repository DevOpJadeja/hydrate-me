"""
Hydrate Me - Alexa Skill for Water Reminder
Main Lambda handler for the skill.
"""

import logging
from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.dispatch_components import AbstractRequestHandler, AbstractExceptionHandler
from ask_sdk_core.handler_input import HandlerInput
from ask_sdk_core.utils import is_request_type, is_intent_name
from ask_sdk_model import Response
from ask_sdk_model.ui import AskForPermissionsConsentCard

from utils.persistence import UserPreferences
from utils.quotes_manager import QuotesManager
from utils.time_utils import TimeUtils
from utils.reminder_manager import ReminderManager

# Initialize logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Initialize managers
db = UserPreferences()
quotes_manager = QuotesManager()
time_utils = TimeUtils()

# Permissions needed
PERMISSIONS = ["alexa::alerts:reminders:skill:readwrite"]


class LaunchRequestHandler(AbstractRequestHandler):
    """Handler for Skill Launch."""

    def can_handle(self, handler_input):
        return is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        user_id = handler_input.request_envelope.context.system.user.user_id
        settings = db.get_user_settings(user_id)

        speak_output = (
            "Welcome to Hydrate Me! I can remind you to drink water throughout the day. "
            "You can say 'start reminders' to begin, or 'set reminder frequency to 60 minutes' "
            "to customize your reminder schedule. What would you like to do?"
        )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .ask("Would you like to start reminders or adjust your settings?")
            .response
        )


class StartRemindersIntentHandler(AbstractRequestHandler):
    """Handler for starting hydration reminders."""

    def can_handle(self, handler_input):
        return is_intent_name("StartRemindersIntent")(handler_input)

    def handle(self, handler_input):
        user_id = handler_input.request_envelope.context.system.user.user_id
        service_client = handler_input.service_client_factory
        reminder_service = service_client.get_reminder_management_service()

        # Check for permissions
        permissions = handler_input.request_envelope.context.system.user.permissions
        if not permissions or not permissions.consent_token:
            speak_output = (
                "I need your permission to create reminders. "
                "Please check your Alexa app to grant reminder permissions."
            )
            return (
                handler_input.response_builder
                .speak(speak_output)
                .set_card(AskForPermissionsConsentCard(permissions=PERMISSIONS))
                .response
            )

        # Get user settings
        settings = db.get_user_settings(user_id)
        frequency = settings['frequency']
        start_time = settings['start_time']
        end_time = settings['end_time']

        # Try to get user's location for sunrise/sunset
        device_id = handler_input.request_envelope.context.system.device.device_id
        try:
            device_addr_service = service_client.get_device_address_service()
            coordinates = device_addr_service.get_full_address(device_id)

            if coordinates and hasattr(coordinates, 'latitude') and hasattr(coordinates, 'longitude'):
                latitude = float(coordinates.latitude)
                longitude = float(coordinates.longitude)

                # Calculate sunrise/sunset
                sunrise, sunset = time_utils.calculate_sunrise_sunset(latitude, longitude)
                start_time = sunrise
                end_time = sunset

                # Update settings with calculated times
                db.update_time_window(user_id, start_time, end_time)
        except Exception as e:
            logger.info(f"Could not get location: {e}")
            # Use default or user-set times

        # Create reminder manager
        reminder_mgr = ReminderManager(reminder_service)

        # Delete any existing reminders first
        reminder_mgr.delete_all_reminders()

        # Schedule new reminders
        reminder_ids = reminder_mgr.schedule_recurring_reminders(
            frequency, start_time, end_time, quotes_manager
        )

        # Mark reminders as active
        db.set_reminders_active(user_id, True)

        # Format times for speech
        start_speech = time_utils.format_time_for_speech(start_time)
        end_speech = time_utils.format_time_for_speech(end_time)

        if reminder_ids:
            speak_output = (
                f"Great! I've set up your hydration reminders. "
                f"You'll receive reminders every {frequency} minutes "
                f"from {start_speech} to {end_speech}. "
                f"I've created {len(reminder_ids)} reminders for the next week. "
                "Stay hydrated!"
            )
        else:
            speak_output = (
                "I had trouble creating your reminders. "
                "Please make sure I have the necessary permissions and try again."
            )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .response
        )


class StopRemindersIntentHandler(AbstractRequestHandler):
    """Handler for stopping hydration reminders."""

    def can_handle(self, handler_input):
        return is_intent_name("StopRemindersIntent")(handler_input)

    def handle(self, handler_input):
        user_id = handler_input.request_envelope.context.system.user.user_id
        service_client = handler_input.service_client_factory
        reminder_service = service_client.get_reminder_management_service()

        # Check for permissions
        permissions = handler_input.request_envelope.context.system.user.permissions
        if not permissions or not permissions.consent_token:
            speak_output = "I need permission to manage your reminders."
            return (
                handler_input.response_builder
                .speak(speak_output)
                .set_card(AskForPermissionsConsentCard(permissions=PERMISSIONS))
                .response
            )

        # Create reminder manager and delete all reminders
        reminder_mgr = ReminderManager(reminder_service)
        deleted_count = reminder_mgr.delete_all_reminders()

        # Mark reminders as inactive
        db.set_reminders_active(user_id, False)

        speak_output = (
            f"I've cancelled all {deleted_count} of your hydration reminders. "
            "You can say 'start reminders' anytime you want to resume them."
        )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .response
        )


class SetFrequencyIntentHandler(AbstractRequestHandler):
    """Handler for setting reminder frequency."""

    def can_handle(self, handler_input):
        return is_intent_name("SetFrequencyIntent")(handler_input)

    def handle(self, handler_input):
        user_id = handler_input.request_envelope.context.system.user.user_id
        slots = handler_input.request_envelope.request.intent.slots

        # Get frequency from slot
        frequency_slot = slots.get('frequency')
        if not frequency_slot or not frequency_slot.value:
            speak_output = (
                "I didn't catch that. Please say a valid frequency: "
                "45, 60, 75, or 90 minutes."
            )
            return (
                handler_input.response_builder
                .speak(speak_output)
                .ask("What frequency would you like? 45, 60, 75, or 90 minutes?")
                .response
            )

        try:
            frequency = int(frequency_slot.value)
        except ValueError:
            frequency = 0

        # Validate frequency
        if frequency not in [45, 60, 75, 90]:
            speak_output = (
                f"{frequency} minutes is not a valid option. "
                "Please choose 45, 60, 75, or 90 minutes."
            )
            return (
                handler_input.response_builder
                .speak(speak_output)
                .ask("What frequency would you like? 45, 60, 75, or 90 minutes?")
                .response
            )

        # Update frequency
        db.update_frequency(user_id, frequency)

        # Check if reminders are active
        settings = db.get_user_settings(user_id)
        if settings['reminders_active']:
            speak_output = (
                f"I've updated your reminder frequency to every {frequency} minutes. "
                "Say 'start reminders' to apply this change, or it will take effect "
                "the next time you start your reminders."
            )
        else:
            speak_output = (
                f"I've set your reminder frequency to every {frequency} minutes. "
                "Say 'start reminders' when you're ready to begin."
            )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .response
        )


class SetTimeWindowIntentHandler(AbstractRequestHandler):
    """Handler for setting reminder time window."""

    def can_handle(self, handler_input):
        return is_intent_name("SetTimeWindowIntent")(handler_input)

    def handle(self, handler_input):
        user_id = handler_input.request_envelope.context.system.user.user_id
        slots = handler_input.request_envelope.request.intent.slots

        # Get times from slots
        start_slot = slots.get('startTime')
        end_slot = slots.get('endTime')

        if not start_slot or not start_slot.value:
            speak_output = "What time should I start sending reminders?"
            return (
                handler_input.response_builder
                .speak(speak_output)
                .ask(speak_output)
                .response
            )

        if not end_slot or not end_slot.value:
            speak_output = "What time should I stop sending reminders?"
            return (
                handler_input.response_builder
                .speak(speak_output)
                .ask(speak_output)
                .response
            )

        # Parse times
        start_time = time_utils.parse_alexa_time(start_slot.value)
        end_time = time_utils.parse_alexa_time(end_slot.value)

        if not start_time or not end_time:
            speak_output = (
                "I couldn't understand those times. "
                "Please try again with times like 8 AM to 8 PM."
            )
            return (
                handler_input.response_builder
                .speak(speak_output)
                .ask("What time window would you like?")
                .response
            )

        # Validate time window
        if not time_utils.validate_time_window(start_time, end_time):
            speak_output = (
                "That time window doesn't seem right. "
                "Please provide a valid start and end time."
            )
            return (
                handler_input.response_builder
                .speak(speak_output)
                .ask("What time window would you like?")
                .response
            )

        # Update time window
        db.update_time_window(user_id, start_time, end_time)

        # Format for speech
        start_speech = time_utils.format_time_for_speech(start_time)
        end_speech = time_utils.format_time_for_speech(end_time)

        # Check if reminders are active
        settings = db.get_user_settings(user_id)
        if settings['reminders_active']:
            speak_output = (
                f"I've updated your reminder window to {start_speech} to {end_speech}. "
                "Say 'start reminders' to apply this change."
            )
        else:
            speak_output = (
                f"I've set your reminder window to {start_speech} to {end_speech}. "
                "Say 'start reminders' when you're ready to begin."
            )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .response
        )


class GetStatusIntentHandler(AbstractRequestHandler):
    """Handler for getting current settings."""

    def can_handle(self, handler_input):
        return is_intent_name("GetStatusIntent")(handler_input)

    def handle(self, handler_input):
        user_id = handler_input.request_envelope.context.system.user.user_id
        settings = db.get_user_settings(user_id)

        frequency = settings['frequency']
        start_time = settings['start_time']
        end_time = settings['end_time']
        active = settings['reminders_active']

        start_speech = time_utils.format_time_for_speech(start_time)
        end_speech = time_utils.format_time_for_speech(end_time)

        status = "active" if active else "not active"

        speak_output = (
            f"Your hydration reminders are currently {status}. "
            f"Your reminder frequency is every {frequency} minutes, "
            f"from {start_speech} to {end_speech}."
        )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .response
        )


class HelpIntentHandler(AbstractRequestHandler):
    """Handler for Help Intent."""

    def can_handle(self, handler_input):
        return is_intent_name("AMAZON.HelpIntent")(handler_input)

    def handle(self, handler_input):
        speak_output = (
            "Hydrate Me helps you stay healthy by reminding you to drink water. "
            "You can say 'start reminders' to begin receiving hydration reminders. "
            "You can customize the frequency by saying 'set reminder frequency to 60 minutes'. "
            "Valid frequencies are 45, 60, 75, or 90 minutes. "
            "You can also set your reminder time window by saying "
            "'set reminder time window from 8 AM to 8 PM'. "
            "To stop reminders, just say 'stop reminders'. What would you like to do?"
        )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .ask("What would you like to do?")
            .response
        )


class CancelOrStopIntentHandler(AbstractRequestHandler):
    """Single handler for Cancel and Stop Intent."""

    def can_handle(self, handler_input):
        return (is_intent_name("AMAZON.CancelIntent")(handler_input) or
                is_intent_name("AMAZON.StopIntent")(handler_input))

    def handle(self, handler_input):
        speak_output = "Stay hydrated! Goodbye!"

        return (
            handler_input.response_builder
            .speak(speak_output)
            .response
        )


class FallbackIntentHandler(AbstractRequestHandler):
    """Handler for Fallback Intent."""

    def can_handle(self, handler_input):
        return is_intent_name("AMAZON.FallbackIntent")(handler_input)

    def handle(self, handler_input):
        speak_output = (
            "I'm not sure I understand. You can say 'start reminders', "
            "'set reminder frequency', or 'stop reminders'. What would you like to do?"
        )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .ask("What would you like to do?")
            .response
        )


class SessionEndedRequestHandler(AbstractRequestHandler):
    """Handler for Session End."""

    def can_handle(self, handler_input):
        return is_request_type("SessionEndedRequest")(handler_input)

    def handle(self, handler_input):
        # Any cleanup logic goes here
        return handler_input.response_builder.response


class CatchAllExceptionHandler(AbstractExceptionHandler):
    """Generic error handling."""

    def can_handle(self, handler_input, exception):
        return True

    def handle(self, handler_input, exception):
        logger.error(exception, exc_info=True)

        speak_output = (
            "Sorry, I had trouble doing what you asked. Please try again."
        )

        return (
            handler_input.response_builder
            .speak(speak_output)
            .ask(speak_output)
            .response
        )


# Skill Builder
sb = SkillBuilder()

# Register request handlers
sb.add_request_handler(LaunchRequestHandler())
sb.add_request_handler(StartRemindersIntentHandler())
sb.add_request_handler(StopRemindersIntentHandler())
sb.add_request_handler(SetFrequencyIntentHandler())
sb.add_request_handler(SetTimeWindowIntentHandler())
sb.add_request_handler(GetStatusIntentHandler())
sb.add_request_handler(HelpIntentHandler())
sb.add_request_handler(CancelOrStopIntentHandler())
sb.add_request_handler(FallbackIntentHandler())
sb.add_request_handler(SessionEndedRequestHandler())

# Register exception handler
sb.add_exception_handler(CatchAllExceptionHandler())

# Lambda handler
lambda_handler = sb.lambda_handler()
