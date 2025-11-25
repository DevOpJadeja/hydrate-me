# Quick Start Guide - Hydrate Me

Get your Hydrate Me Alexa skill up and running in minutes!

## Prerequisites

- Amazon Developer Account (free) - [Sign up here](https://developer.amazon.com/)
- Python 3.12 installed (for local testing)
- An Alexa-enabled device or the Alexa app (for testing)

## Option 1: Alexa-Hosted Deployment (Recommended for Beginners)

**Estimated time: 15 minutes**

### Step 1: Create the Skill

1. Go to [Alexa Developer Console](https://developer.amazon.com/alexa/console/ask)
2. Click **"Create Skill"**
3. Enter these details:
   - Skill name: `Hydrate Me`
   - Default language: `English (US)`
   - Model: `Custom`
   - Hosting: `Alexa-Hosted (Python)`
4. Click **"Create skill"**
5. Choose template: `Start from Scratch`

### Step 2: Configure Interaction Model

1. In the left menu, click **"JSON Editor"**
2. Copy the entire content from: `skill-package/interactionModels/custom/en-US.json`
3. Paste it into the JSON Editor (replace all existing content)
4. Click **"Save Model"**
5. Click **"Build Model"** (wait for it to complete)

### Step 3: Upload Your Code

1. Click the **"Code"** tab at the top
2. Replace the files as follows:

   **Delete existing files and create these:**

   - `lambda_function.py` ← Copy from `lambda/lambda_function.py`
   - `quotes.json` ← Copy from `lambda/quotes.json`
   - `requirements.txt` ← Copy from `lambda/requirements.txt`

   **Create folder `utils/` and add:**

   - `utils/__init__.py` ← Copy from `lambda/utils/__init__.py`
   - `utils/persistence.py` ← Copy from `lambda/utils/persistence.py`
   - `utils/quotes_manager.py` ← Copy from `lambda/utils/quotes_manager.py`
   - `utils/reminder_manager.py` ← Copy from `lambda/utils/reminder_manager.py`
   - `utils/time_utils.py` ← Copy from `lambda/utils/time_utils.py`

3. Click **"Save"**
4. Click **"Deploy"** (wait for deployment to complete)

### Step 4: Enable Permissions

1. Click the **"Build"** tab
2. In the left menu, click **"Permissions"**
3. Enable these permissions:
   - ☑ **Reminders - Read/Write**
   - ☑ **Device Address - Full Address** (optional, for location-based times)
4. Click **"Save"**

### Step 5: Test Your Skill

1. Click the **"Test"** tab at the top
2. Enable testing: Select **"Development"** from dropdown
3. Try these commands:
   - Type or say: `open hydrate me`
   - Follow up: `start reminders`
   - Try: `set reminder frequency to 45 minutes`
   - Try: `what's my status`

### Step 6: Grant Permissions (First Time)

When you test "start reminders":
1. Alexa will ask for permission
2. Check your Alexa app on your phone
3. Grant reminder permissions
4. Try "start reminders" again

### Step 7: Test on Your Device

1. Open Alexa app on your phone
2. Go to **Skills & Games** → **Your Skills** → **Dev**
3. Find **"Hydrate Me"**
4. Enable it if needed
5. Say to your Echo: **"Alexa, open Hydrate Me"**

**🎉 Congratulations! Your skill is live!**

---

## Option 2: Local Testing (For Development)

**Estimated time: 10 minutes**

### Step 1: Install Dependencies

```bash
cd lambda
pip install -r requirements.txt
```

### Step 2: Run Tests

```bash
python test_local.py
```

You should see:
```
✓ ALL TESTS PASSED!
```

### Step 3: Test with Flask (Optional)

```bash
pip install flask
python flask_app.py
```

Then use ngrok to expose it (see DEPLOYMENT.md for details).

---

## Common Issues & Solutions

### Issue: "I couldn't find the skill named..."

**Solution**:
- Make sure you're using the exact phrase: "Alexa, open Hydrate Me"
- Verify the skill is enabled in your Alexa app

### Issue: "I need permission to create reminders"

**Solution**:
1. Open Alexa app on phone
2. Go to Skills & Games → Your Skills → Dev
3. Select "Hydrate Me"
4. Enable permissions

### Issue: Skill not responding

**Solution**:
- Check the "Code" tab for deployment errors
- Look at CloudWatch logs (in Code tab, click "Logs")
- Verify all files were uploaded correctly

### Issue: "I had trouble doing what you asked"

**Solution**:
- Check that the model was built successfully
- Verify the JSON editor has no syntax errors
- Check logs for specific error messages

---

## Next Steps

### Customize Your Skill

1. **Add more quotes**: Edit `lambda/quotes.json`
2. **Change default frequency**: Edit defaults in `lambda/utils/persistence.py`
3. **Modify voice responses**: Edit speech output in `lambda/lambda_function.py`

### Share with Friends

1. Add beta testers in the Developer Console
2. They can enable the skill from their Alexa app
3. Gather feedback and improve!

### Publish Your Skill (Optional)

1. Fill out Publishing Information
2. Add privacy policy URL
3. Submit for certification
4. Make it available to everyone!

---

## Voice Commands Cheat Sheet

| Command | What it does |
|---------|-------------|
| `Alexa, open Hydrate Me` | Launch the skill |
| `start reminders` | Begin hydration reminders |
| `stop reminders` | Cancel all reminders |
| `set reminder frequency to 60 minutes` | Change frequency (45/60/75/90) |
| `set reminder time window from 8 AM to 8 PM` | Set custom hours |
| `what's my status` | Check current settings |
| `help` | Get help information |

---

## Support

- 📖 Full documentation: See `README.md`
- 🚀 Deployment options: See `DEPLOYMENT.md`
- 💬 Alexa Developer Forums: [forums.developer.amazon.com](https://forums.developer.amazon.com/spaces/165/index.html)

---

**Happy hydrating! 💧**
