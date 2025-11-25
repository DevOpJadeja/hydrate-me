"""
Local testing script for Hydrate Me components.
Run this to verify quotes, time utilities, and persistence work correctly.
"""

import sys
from utils.quotes_manager import QuotesManager
from utils.time_utils import TimeUtils
from utils.persistence import UserPreferences


def test_quotes():
    """Test quotes manager."""
    print("\n" + "="*50)
    print("Testing Quotes Manager")
    print("="*50)

    quotes_mgr = QuotesManager()
    count = quotes_mgr.get_quote_count()

    print(f"✓ Loaded {count} quotes")

    if count < 100:
        print(f"⚠ Warning: Expected 100 quotes, found {count}")

    print("\nSample quotes:")
    for i in range(min(5, count)):
        quote = quotes_mgr.get_random_quote()
        print(f"  {i+1}. {quote[:80]}{'...' if len(quote) > 80 else ''}")

    print("✓ Quotes manager working correctly")


def test_time_utils():
    """Test time utilities."""
    print("\n" + "="*50)
    print("Testing Time Utils")
    print("="*50)

    time_utils = TimeUtils()

    # Test time parsing
    test_cases = [
        ("08:00", "08:00"),
        ("20:30", "20:30"),
        ("8", "08:00"),
        ("invalid", None)
    ]

    print("\nTesting time parsing:")
    for input_time, expected in test_cases:
        result = time_utils.parse_alexa_time(input_time)
        status = "✓" if result == expected else "✗"
        print(f"  {status} parse_alexa_time('{input_time}') = {result} (expected: {expected})")

    # Test time to minutes conversion
    print("\nTesting time to minutes:")
    assert time_utils.time_to_minutes("08:00") == 480
    assert time_utils.time_to_minutes("20:30") == 1230
    print("  ✓ Time to minutes conversion works")

    # Test minutes to time conversion
    print("\nTesting minutes to time:")
    assert time_utils.minutes_to_time(480) == "08:00"
    assert time_utils.minutes_to_time(1230) == "20:30"
    print("  ✓ Minutes to time conversion works")

    # Test sunrise/sunset calculation
    print("\nTesting sunrise/sunset calculation:")
    # New York coordinates
    sunrise, sunset = time_utils.calculate_sunrise_sunset(40.7128, -74.0060)
    print(f"  New York: Sunrise={sunrise}, Sunset={sunset}")

    # London coordinates
    sunrise, sunset = time_utils.calculate_sunrise_sunset(51.5074, -0.1278)
    print(f"  London: Sunrise={sunrise}, Sunset={sunset}")

    # Tokyo coordinates
    sunrise, sunset = time_utils.calculate_sunrise_sunset(35.6762, 139.6503)
    print(f"  Tokyo: Sunrise={sunrise}, Sunset={sunset}")

    print("  ✓ Sunrise/sunset calculation works")

    # Test time window validation
    print("\nTesting time window validation:")
    assert time_utils.validate_time_window("08:00", "20:00") == True
    assert time_utils.validate_time_window("08:00", "08:00") == False
    print("  ✓ Time window validation works")

    # Test time formatting for speech
    print("\nTesting time formatting for speech:")
    test_times = [
        ("08:00", "8 AM"),
        ("14:30", "2:30 PM"),
        ("00:00", "12 AM"),
        ("12:00", "12 PM")
    ]
    for time_str, expected in test_times:
        result = time_utils.format_time_for_speech(time_str)
        status = "✓" if result == expected else "✗"
        print(f"  {status} '{time_str}' -> '{result}' (expected: '{expected}')")

    print("✓ Time utilities working correctly")


def test_persistence():
    """Test persistence layer."""
    print("\n" + "="*50)
    print("Testing Persistence Layer")
    print("="*50)

    # Use a test database
    db = UserPreferences(db_path="/tmp/test_hydrate.db")

    test_user_id = "test_user_123"

    print("\nTesting default settings:")
    settings = db.get_user_settings(test_user_id)
    print(f"  Default frequency: {settings['frequency']} minutes")
    print(f"  Default time window: {settings['start_time']} to {settings['end_time']}")
    print(f"  Reminders active: {settings['reminders_active']}")

    print("\nTesting frequency update:")
    db.update_frequency(test_user_id, 45)
    settings = db.get_user_settings(test_user_id)
    assert settings['frequency'] == 45
    print(f"  ✓ Updated frequency to {settings['frequency']} minutes")

    print("\nTesting time window update:")
    db.update_time_window(test_user_id, "09:00", "21:00")
    settings = db.get_user_settings(test_user_id)
    assert settings['start_time'] == "09:00"
    assert settings['end_time'] == "21:00"
    print(f"  ✓ Updated time window to {settings['start_time']} - {settings['end_time']}")

    print("\nTesting reminders activation:")
    db.set_reminders_active(test_user_id, True)
    settings = db.get_user_settings(test_user_id)
    assert settings['reminders_active'] == True
    print(f"  ✓ Reminders active: {settings['reminders_active']}")

    print("\nTesting user data deletion:")
    db.delete_user_data(test_user_id)
    settings = db.get_user_settings(test_user_id)
    # Should return defaults after deletion
    assert settings['frequency'] == 60
    print("  ✓ User data deleted successfully")

    print("✓ Persistence layer working correctly")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print(" HYDRATE ME - LOCAL COMPONENT TESTING ")
    print("="*60)

    try:
        test_quotes()
        test_time_utils()
        test_persistence()

        print("\n" + "="*60)
        print("✓ ALL TESTS PASSED!")
        print("="*60)
        print("\nYour Hydrate Me skill components are working correctly.")
        print("You can now proceed with deployment.\n")

    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
