# Hydrate Me - Alexa Skill

A smart hydration reminder Alexa skill that helps you stay healthy by reminding you to drink water throughout the day. Each reminder includes a motivational health quote to keep you inspired!

## Features

- **Smart Reminders**: Set reminders at predefined frequencies (45, 60, 75, or 90 minutes)
- **Motivational Quotes**: Each reminder includes a random health/hydration quote from a collection of 100 quotes
- **Automatic Time Windows**: Reminders automatically adjust to your location's sunrise/sunset times
- **Custom Time Windows**: Set your own reminder schedule (e.g., "8 AM to 8 PM")
- **No Data Collection**: Uses device location only for sunrise/sunset calculation; no data is stored
- **Easy Control**: Start, stop, and customize reminders with simple voice commands

## Invocation

**"Alexa, open Hydrate Me"**

## Voice Commands

### Start Reminders
- "Alexa, ask Hydrate Me to start reminders"
- "Alexa, tell Hydrate Me to begin reminders"
- "Alexa, ask Hydrate Me to remind me to drink water"

### Stop Reminders
- "Alexa, ask Hydrate Me to stop reminders"
- "Alexa, tell Hydrate Me to cancel reminders"

### Set Frequency
- "Alexa, ask Hydrate Me to set reminder frequency to 60 minutes"
- "Alexa, tell Hydrate Me to remind me every 45 minutes"

Valid frequencies: **45, 60, 75, or 90 minutes**

### Set Time Window
- "Alexa, ask Hydrate Me to set reminder time window from 8 AM to 8 PM"
- "Alexa, tell Hydrate Me to remind me from 9 in the morning to 9 in the evening"

### Check Settings
- "Alexa, ask Hydrate Me what's my status"
- "Alexa, ask Hydrate Me what are my settings"

### Help
- "Alexa, ask Hydrate Me for help"

## How It Works

1. **Launch the skill**: Say "Alexa, open Hydrate Me"
2. **Grant permissions**: The skill will ask for reminder permissions (one-time setup)
3. **Start reminders**: Say "start reminders"
4. **Customize (optional)**: Set your preferred frequency and time window
5. **Stay hydrated**: Alexa will remind you to drink water with motivational quotes!

### Automatic Time Windows

By default, reminders are sent between sunrise and sunset based on your device's location. If location is not available, the default window is 8 AM to 8 PM.

### Local Quotes

The skill includes 100 health and hydration quotes stored locally in `lambda/quotes.json`. A random quote is selected for each reminder, so you'll hear different motivational messages throughout the day!

## Project Structure

```
hydrate/
├── lambda/
│   ├── lambda_function.py          # Main skill handler
│   ├── quotes.json                 # 100 health/hydration quotes
│   ├── requirements.txt            # Python dependencies
│   └── utils/
│       ├── __init__.py
│       ├── persistence.py          # SQLite database for user settings
│       ├── quotes_manager.py       # Manages quote selection
│       ├── time_utils.py           # Time parsing and sunrise/sunset
│       └── reminder_manager.py     # Alexa Reminders API integration
├── skill-package/
│   ├── skill.json                  # Skill manifest
│   └── interactionModels/
│       └── custom/
│           └── en-US.json          # Interaction model
└── README.md
```

## Deployment Options

Since you want to avoid AWS Lambda, here are alternative deployment options:

### Option 1: Alexa-Hosted Skills (Recommended)

This is the easiest option and doesn't require you to manage AWS directly.

1. **Install ASK CLI**:
   ```bash
   npm install -g ask-cli
   ask configure
   ```

2. **Initialize Alexa-hosted skill**:
   ```bash
   ask new --hosted-skill-id YOUR_SKILL_ID
   ```

3. **Deploy your code**:
   - Copy the contents of `lambda/` to the skill's code directory
   - Copy the contents of `skill-package/` to the skill package directory
   - Use the ASK CLI or Alexa Developer Console to deploy

4. **Grant permissions**: Make sure to enable the required permissions in the Developer Console

### Option 2: Self-Hosted HTTPS Endpoint

You can host the skill on any server with HTTPS (Heroku, Render, DigitalOcean, etc.)

1. **Install dependencies**:
   ```bash
   cd lambda
   pip install -r requirements.txt
   ```

2. **Create a Flask wrapper** (example):
   ```python
   from flask import Flask, request
   from lambda_function import lambda_handler

   app = Flask(__name__)

   @app.route('/', methods=['POST'])
   def alexa_skill():
       event = request.get_json()
       context = {}
       response = lambda_handler(event, context)
       return response

   if __name__ == '__main__':
       app.run(ssl_context='adhoc')
   ```

3. **Deploy to your hosting service**

4. **Update skill.json** with your HTTPS endpoint URL

### Option 3: Using Docker

1. **Create Dockerfile**:
   ```dockerfile
   FROM python:3.12-slim

   WORKDIR /app
   COPY lambda/ /app/

   RUN pip install -r requirements.txt

   CMD ["python", "app.py"]
   ```

2. **Build and deploy**:
   ```bash
   docker build -t hydrate-me .
   docker run -p 443:443 hydrate-me
   ```

## Local Development and Testing

### Install Dependencies

```bash
cd lambda
pip install -r requirements.txt
```

### Test Locally

You can test the skill logic locally using the ASK CLI:

```bash
ask dialog --locale en-US
```

Or use the Alexa Developer Console's Test tab for interactive testing.

### Testing Without Device

Use the Alexa Simulator in the Developer Console to test voice interactions without a physical device.

## Configuration

### Permissions Required

The skill requires the following permissions (configured in `skill.json`):
- `alexa::alerts:reminders:skill:readwrite` - To create and manage reminders
- `alexa::devices:all:geolocation:read` - To get device location for sunrise/sunset (optional)

### Database

User preferences are stored in a SQLite database (`/tmp/hydrate_me.db` by default). This includes:
- Reminder frequency
- Start time
- End time
- Reminder active status

**Note**: If deploying to a serverless platform, the database may reset between invocations. For production use, consider using a persistent database service.

### Modifying Quotes

To add or modify quotes, edit `lambda/quotes.json`. The file contains a JSON array of quote strings:

```json
{
  "quotes": [
    "Your quote here",
    "Another quote here"
  ]
}
```

## Default Settings

- **Frequency**: 60 minutes
- **Time Window**: 8:00 AM - 8:00 PM (or sunrise to sunset if location is available)
- **Reminders**: Inactive (must be started by user)

## Privacy

This skill:
- ✅ Does NOT collect or store personal information
- ✅ Uses location only for sunrise/sunset calculation
- ✅ Stores only reminder preferences locally
- ✅ Does NOT send data to external services
- ✅ All quotes are stored locally (no internet fetching)

## Troubleshooting

### "I need permission to create reminders"

Grant reminder permissions in the Alexa app:
1. Open Alexa app
2. Go to Skills & Games
3. Find "Hydrate Me"
4. Enable permissions for Reminders

### Reminders not working

1. Verify permissions are granted
2. Check that reminders are started ("start reminders")
3. Ensure time window is valid
4. Check device timezone settings

### Cannot find skill

Make sure:
1. Skill is deployed and enabled
2. Using the correct invocation name: "Hydrate Me"
3. Skill is enabled in your Alexa app

## Python Version

This skill is built for **Python 3.12**. Make sure your deployment environment supports Python 3.12.

## Dependencies

- `ask-sdk-core` - Alexa Skills Kit SDK
- `ask-sdk-model` - Alexa SDK models
- `ask-sdk-runtime` - SDK runtime components

All other dependencies (SQLite, JSON) are part of Python's standard library.

## Contributing

Feel free to modify and enhance this skill! Some ideas:
- Add more quotes
- Support for multiple languages
- Integration with fitness trackers
- Hydration goal tracking
- Custom reminder sounds

## License

This project is provided as-is for educational and personal use.

## Support

For issues with:
- **Alexa Skills Kit**: Visit [Alexa Developer Forums](https://forums.developer.amazon.com/spaces/165/index.html)
- **This skill**: Check the code and configuration files in this repository

## Version

**1.0.0** - Initial release

---

**Stay hydrated! 💧**
