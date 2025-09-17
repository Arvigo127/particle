from flask import Blueprint
from firebase_admin import auth, credentials, initialize_app
from config import pyrebase_config, fbAdminCred
import pyrebase

bp = Blueprint('main', __name__)

py = pyrebase.initialize_app(pyrebase_config)
pyauth = py.auth()
firebase = initialize_app(fbAdminCred)

from app.routes import api_routes 
from app.routes import auth_routes