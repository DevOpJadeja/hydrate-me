"""
Flask wrapper for Hydrate Me Alexa Skill
Use this for deploying to HTTPS endpoints (Heroku, Render, etc.)
"""

from flask import Flask, request, jsonify
from lambda_function import sb
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route('/', methods=['POST'])
def alexa_skill():
    """
    Main endpoint for Alexa skill requests.
    """
    try:
        # Get the request body
        event = request.get_json()

        # Log the request for debugging
        logger.info(f"Received request: {event.get('request', {}).get('type', 'Unknown')}")

        # Create a mock context object
        context = type('Context', (), {
            'invoked_function_arn': None,
            'client_context': None,
            'identity': None
        })()

        # Get the skill handler
        handler = sb.lambda_handler()

        # Process the request
        response = handler(event, context)

        # Return the response
        return jsonify(response)

    except Exception as e:
        logger.error(f"Error processing request: {e}", exc_info=True)
        return jsonify({
            'version': '1.0',
            'response': {
                'outputSpeech': {
                    'type': 'PlainText',
                    'text': 'Sorry, I encountered an error processing your request.'
                },
                'shouldEndSession': True
            }
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring.
    """
    return jsonify({
        'status': 'healthy',
        'service': 'Hydrate Me Alexa Skill'
    }), 200


if __name__ == '__main__':
    # For development only - use a proper WSGI server in production
    # Example: gunicorn flask_app:app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False  # Set to False in production
    )
