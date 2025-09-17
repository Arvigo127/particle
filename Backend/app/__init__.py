from flask import Flask
from flask_cors import CORS 
from app.cloud_storage import CloudStorage
from config import Config
from app import database
from app import models

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(app, resources={r"/*": {"origins": "http://0.0.0.0:5173"}}, supports_credentials=True)
    database.init_app(app)

    app.cloud_storage = CloudStorage()

    if 'main' not in app.blueprints:
        from app.routes import bp as main_bp
        app.register_blueprint(main_bp)

    return app
