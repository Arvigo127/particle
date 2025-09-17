from google.cloud import storage
import os
from config import CLOUD_STORAGE_BUCKET, GCS_CRED_PATH
from datetime import datetime, timedelta

class CloudStorage:
    testing_mode : bool

    def __init__(self, client=None):
        if os.getenv("FLASK_ENV") == 'testing':
            print("initializing cloud storage in testing mode")
            self.testing_mode = True
        else:
            self.testing_mode = False
            self.gcs = storage.Client.from_service_account_json(GCS_CRED_PATH)
            self.bucket = self.gcs.get_bucket(CLOUD_STORAGE_BUCKET)

    def upload_file(self, file_path : str, filename : str):
        if self.testing_mode:
            return "fake-signed-url.com/resource"

        blob = self.bucket.blob(filename)
        blob.upload_from_filename(file_path)
        return blob.generate_signed_url(expiration=datetime.now() + timedelta(minutes=5))
    
    def retrieve_file(self, filename : str):
        """
        Returns signed link to already existing content. 
        """
        if self.testing_mode:
            return "fake-signed-url.com/resource"
        
        blob = self.bucket.blob(filename)
        return blob.generate_signed_url(expiration=datetime.now() + timedelta(minutes=5))