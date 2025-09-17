#all backend config should go here
#Be careful!! Do not put any secret keys here. They should be loaded from environment variables 
import os
from dotenv import load_dotenv
from firebase_admin import credentials

# Load environment variables from .env file
load_dotenv()

DB_PASSWORD =os.getenv("DB_PASSWORD")
DB_NAME =os.getenv("DB_NAME")
DB_HOST = os.getenv("DB_HOST")
PROJECT_ID =os.getenv("PROJECT_ID")
DB_INSTANCE_NAME =os.getenv("DB_INSTANCE_NAME")
CLOUD_STORAGE_BUCKET=os.getenv("CLOUD_STORAGE_BUCKET")
CLOUD_INSTANCE_NAME=os.getenv("CLOUD_INSTANCE_NAME")
GCS_CRED_PATH = os.getenv("GCS_CRED_PATH", "app/credentials/serviceAcc.json")
FIREBASE_CRED_PATH = os.getenv("FIREBASE_CRED_PATH", "app/credentials/fbAdminConfig.json")
ALLOWED_EXTENSIONS = [".docx", ".pdf", ".txt"]

fbAdminCred = credentials.Certificate(FIREBASE_CRED_PATH) if os.path.isfile(FIREBASE_CRED_PATH) else None

class Config:
    """Base configuration (default settings)"""
    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = False
    TESTING = False
    #mysql+pymysql://<db_user>:<db_pass>@<db_host>:<db_port>/<db_name>
    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://root:{DB_PASSWORD}@{DB_HOST}:3306/{DB_NAME}"
                            
    SQLALCHEMY_TRACK_MODIFICATIONS = True

    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    NEWS_API_KEY = os.getenv("NEWS_API_KEY")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    MAX_CONTENT_LENGTH = 1024 * 1024 * 32 #32MB max upload size 


class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True


class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    OPENAI_API_KEY = "test-openai-key"  # Mock key for testing
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    GOOGLE_CLOUD_STORAGE_DISABLED = True
    GCS_CRED_PATH = "dummy/path"
    FIREBASE_CRED_PATH = "dummy/path"
    SECRET_KEY = 'sekrit!'

    
class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False


# Dictionary to fetch the right config
config_dict = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}

"""
Note that the firebase APIkey here only serves as an identifier, not as credentials, 
so it is okay and in fact necessary to include them in source code. This is not standard 
practice and should not be the case for other API keys. 

https://firebase.google.com/docs/projects/api-keys#general-info
"""
pyrebase_config = {
    "apiKey": "AIzaSyAh4B5I3IlNDp76wZGsWpEzbRfkfx0lR_s",
    "authDomain": "particle-450013.firebaseapp.com",
    "projectId": "particle-450013",
    "storageBucket": "particle-450013.firebasestorage.app",
    "messagingSenderId": "607404456683",
    "appId": "1:607404456683:web:9e29339bf4f74190b39cae",
    "measurementId": "G-JLJZ65VMJ0",
    'databaseURL': ""
}
