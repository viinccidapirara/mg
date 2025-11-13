from flask import Blueprint

# Initialize the routes blueprint
routes_bp = Blueprint('routes', __name__)

# Import the airtime routes to register them
from .airtime_routes import *  # This will import all routes defined in airtime_routes.py

def register_routes(app):
    app.register_blueprint(routes_bp)