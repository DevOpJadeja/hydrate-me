# Deployment Guide for Hydrate Me

This guide covers various deployment options for the Hydrate Me Alexa skill without using AWS Lambda directly.

## Table of Contents

1. [Alexa-Hosted Skills (Easiest)](#alexa-hosted-skills)
2. [Heroku Deployment](#heroku-deployment)
3. [Render.com Deployment](#rendercom-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Local Testing with ngrok](#local-testing-with-ngrok)

---

## Alexa-Hosted Skills

**Best for**: Quick deployment without managing servers

Alexa-hosted skills are managed by Amazon and don't require you to set up AWS accounts or manage servers directly.

### Steps:

1. **Go to Alexa Developer Console**:
   - Visit [developer.amazon.com](https://developer.amazon.com/alexa/console/ask)
   - Sign in with your Amazon Developer account

2. **Create a New Skill**:
   - Click "Create Skill"
   - Skill name: "Hydrate Me"
   - Default language: English (US)
   - Choose "Custom" model
   - Choose "Alexa-Hosted (Python)" as hosting method
   - Click "Create Skill"

3. **Upload Your Code**:
   - In the "Code" tab, replace the contents with your files:
     - Copy `lambda/lambda_function.py` to `lambda_function.py`
     - Copy all files from `lambda/utils/` to a `utils/` folder
     - Copy `lambda/quotes.json` to `quotes.json`
     - Replace `requirements.txt` with your requirements

4. **Configure Interaction Model**:
   - In the "Build" tab, go to "JSON Editor"
   - Copy the contents of `skill-package/interactionModels/custom/en-US.json`
   - Paste and save

5. **Set Permissions**:
   - Go to "Build" > "Permissions"
   - Enable "Reminders" permission
   - Enable "Device Address" permission (optional, for location-based times)

6. **Deploy**:
   - Click "Deploy" in the Code tab
   - Wait for deployment to complete

7. **Test**:
   - Go to "Test" tab
   - Enable testing for "Development"
   - Test with voice or text commands

---

## Heroku Deployment

**Best for**: Free hosting with automatic SSL

### Prerequisites:
- Heroku account (free tier available)
- Heroku CLI installed

### Steps:

1. **Add Flask to requirements**:
   ```bash
   cd lambda
   echo "flask==3.0.0" >> requirements.txt
   echo "gunicorn==21.2.0" >> requirements.txt
   ```

2. **Create Procfile**:
   ```bash
   echo "web: gunicorn flask_app:app" > Procfile
   ```

3. **Create Heroku app**:
   ```bash
   heroku create hydrate-me-skill
   ```

4. **Deploy**:
   ```bash
   git add .
   git commit -m "Prepare for Heroku deployment"
   git push heroku master
   ```

5. **Get your endpoint URL**:
   ```bash
   heroku info
   ```
   Your endpoint will be: `https://your-app-name.herokuapp.com/`

6. **Update Skill Configuration**:
   - In Alexa Developer Console, go to "Endpoint"
   - Select "HTTPS"
   - Enter your Heroku URL: `https://your-app-name.herokuapp.com/`
   - Select SSL certificate type: "My development endpoint is a sub-domain of a domain that has a wildcard certificate from a certificate authority"

---

## Render.com Deployment

**Best for**: Modern alternative to Heroku with free tier

### Steps:

1. **Add Flask to requirements** (if not already done):
   ```bash
   cd lambda
   echo "flask==3.0.0" >> requirements.txt
   echo "gunicorn==21.2.0" >> requirements.txt
   ```

2. **Push to GitHub**:
   - Create a GitHub repository
   - Push your code to GitHub

3. **Create Web Service on Render**:
   - Go to [render.com](https://render.com)
   - Click "New" > "Web Service"
   - Connect your GitHub repository
   - Configure:
     - Name: `hydrate-me`
     - Environment: `Python 3`
     - Build Command: `pip install -r lambda/requirements.txt`
     - Start Command: `gunicorn lambda.flask_app:app`
     - Instance Type: Free

4. **Deploy**:
   - Click "Create Web Service"
   - Wait for deployment

5. **Get your endpoint**:
   - Your URL will be: `https://hydrate-me.onrender.com/`

6. **Update Skill Configuration**:
   - In Alexa Developer Console, go to "Endpoint"
   - Select "HTTPS"
   - Enter your Render URL
   - Select appropriate SSL certificate type

---

## Docker Deployment

**Best for**: Containerized deployment to any platform

### Create Dockerfile:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Copy application files
COPY lambda/ /app/

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install flask gunicorn

# Expose port
EXPOSE 5000

# Run the application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "flask_app:app"]
```

### Build and Run:

```bash
# Build the image
docker build -t hydrate-me .

# Run the container
docker run -p 5000:5000 hydrate-me
```

### Deploy to Cloud:

You can deploy this Docker container to:
- **Google Cloud Run**
- **Azure Container Instances**
- **DigitalOcean App Platform**
- **AWS Fargate** (if you want to use AWS but not Lambda)

---

## Local Testing with ngrok

**Best for**: Testing during development

### Prerequisites:
- ngrok installed ([ngrok.com](https://ngrok.com))

### Steps:

1. **Run Flask app locally**:
   ```bash
   cd lambda
   python flask_app.py
   ```

2. **Start ngrok**:
   ```bash
   ngrok http 5000
   ```

3. **Copy the HTTPS URL** (e.g., `https://abc123.ngrok.io`)

4. **Update Skill Endpoint**:
   - In Alexa Developer Console
   - Set endpoint to your ngrok URL
   - Select SSL certificate type: "My development endpoint is a sub-domain of a domain that has a wildcard certificate from a certificate authority"

5. **Test**:
   - Your local code is now accessible to Alexa
   - Make changes and restart Flask app to test

**Note**: Free ngrok URLs change each time you restart ngrok. For persistent development, consider ngrok paid plans or use Alexa-hosted skills.

---

## SSL Certificate Requirements

All Alexa skills require HTTPS endpoints with valid SSL certificates. Here's what to select in the Developer Console:

- **Alexa-hosted, Heroku, Render, etc.**: "My development endpoint is a sub-domain of a domain that has a wildcard certificate from a certificate authority"
- **Your own domain with SSL**: "My development endpoint has a certificate from a trusted certificate authority"

---

## Database Considerations

The SQLite database (`/tmp/hydrate_me.db`) works great for testing but may not persist across deployments on serverless platforms.

### For Production:

Consider using:
- **PostgreSQL** (Heroku Postgres, Render PostgreSQL)
- **MySQL** (AWS RDS, Google Cloud SQL)
- **MongoDB** (MongoDB Atlas)

Update `lambda/utils/persistence.py` to use your chosen database.

---

## Environment Variables

For production deployments, use environment variables for configuration:

```python
import os

DB_PATH = os.getenv('DATABASE_PATH', '/tmp/hydrate_me.db')
```

Set in your hosting platform:
- Heroku: `heroku config:set DATABASE_PATH=/path/to/db`
- Render: Add in Environment Variables section
- Docker: Use `-e` flag or docker-compose

---

## Monitoring and Logs

### Heroku:
```bash
heroku logs --tail
```

### Render:
- Check logs in the Render dashboard

### Docker:
```bash
docker logs <container-id>
```

---

## Testing Your Deployment

1. **Health Check**:
   ```bash
   curl https://your-endpoint.com/health
   ```

2. **Alexa Simulator**:
   - Use the Test tab in Alexa Developer Console
   - Test voice commands without a physical device

3. **Real Device**:
   - Enable skill on your account
   - Test on Echo device or Alexa app

---

## Troubleshooting

### "There was a problem with the requested skill's response"
- Check your endpoint logs
- Verify the endpoint URL is correct
- Ensure SSL certificate is valid

### Timeouts
- Alexa requires responses within 8 seconds
- Optimize database queries
- Consider caching quotes in memory

### Permissions Issues
- Verify permissions are enabled in Developer Console
- Check that users grant permissions in Alexa app

---

## Next Steps

After deployment:
1. Test all voice commands
2. Submit for certification (optional)
3. Monitor logs for errors
4. Gather user feedback
5. Iterate and improve

---

**Need Help?**
- [Alexa Developer Forums](https://forums.developer.amazon.com/spaces/165/index.html)
- [ASK Python SDK Documentation](https://alexa-skills-kit-python-sdk.readthedocs.io/)
