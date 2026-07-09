"""
Application Entry Point

This module serves as the entry point for the Medical Visit Scheduler Flask application.
It creates and runs the Flask application instance, and provides startup endpoints.

Running: python -m app.main or flask run
"""

import os
from dotenv import load_dotenv
from app import create_app
from app.shared.logger import get_logger

# Load environment variables from .env file
load_dotenv()

# Create Flask application
app = create_app(config_name=os.getenv('FLASK_ENV', 'development'))
logger = get_logger(__name__)


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for basic monitoring.
    
    Returns:
        dict: Health status
    """
    return {'status': 'healthy', 'service': 'medical-visit-scheduler-api'}, 200


@app.route('/api', methods=['GET'])
def api_root():
    """
    API root endpoint.
    
    Returns:
        dict: API information and status
    """
    return {
        'service': 'Medical Visit Scheduler API',
        'version': '1.0.0',
        'status': 'running',
        'environment': os.getenv('FLASK_ENV', 'development')
    }, 200


if __name__ == '__main__':
    logger.info(
        f"Starting Medical Visit Scheduler API "
        f"(Environment: {os.getenv('FLASK_ENV', 'development')})"
    )
    
    app.run(
        host=os.getenv('BACKEND_HOST', '0.0.0.0'),
        port=int(os.getenv('BACKEND_PORT', 5000)),
        debug=os.getenv('FLASK_DEBUG', '').lower() in ('true', '1', 'yes')
    )
