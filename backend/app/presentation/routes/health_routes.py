"""
Health Check Blueprint

Simple endpoints for monitoring application health and readiness.
"""

from flask import Blueprint, jsonify
from app.shared.logger import get_logger

logger = get_logger(__name__)

# Create blueprint
health_bp = Blueprint('health', __name__, url_prefix='/api/health')


@health_bp.route('', methods=['GET'])
def health_check():
    """
    Health check endpoint.
    
    Returns basic health status for monitoring.
    """
    return jsonify({
        'status': 'healthy',
        'service': 'medical-visit-scheduler-api',
        'version': '1.0.0'
    }), 200


@health_bp.route('/ready', methods=['GET'])
def readiness_check():
    """
    Readiness probe endpoint.
    
    Checks if the application is ready to handle traffic.
    Can check database connectivity, external services, etc.
    """
    # Future: Add actual readiness checks
    # - Database connectivity
    # - Cache availability
    # - External service connectivity
    
    return jsonify({
        'ready': True,
        'service': 'medical-visit-scheduler-api'
    }), 200


@health_bp.route('/live', methods=['GET'])
def liveness_check():
    """
    Liveness probe endpoint.
    
    Checks if the application process is alive.
    Used by container orchestration systems.
    """
    return jsonify({
        'alive': True,
        'service': 'medical-visit-scheduler-api'
    }), 200
