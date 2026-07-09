"""
WSGI Application Entry Point

This module provides the WSGI application object for production deployments.

WSGI is the standard for Python web applications and is used by production
servers like Gunicorn, Waitress, uWSGI, etc.

Usage with Gunicorn:
    gunicorn -w 4 -b 0.0.0.0:5000 app.wsgi:app

Environment variables are loaded from .env file (or system environment).
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create the WSGI application
from app import create_app

app = create_app(config_name=os.getenv('FLASK_ENV', 'production'))

# Ensure we're in production mode
if app.env != 'production':
    app.logger.warning(
        f"WSGI app running in {app.env} mode. "
        "Set FLASK_ENV=production for production deployments."
    )

if __name__ == '__main__':
    # This should not be used; use an application server instead
    app.run(debug=False)
