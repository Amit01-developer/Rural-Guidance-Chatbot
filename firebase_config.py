import firebase_admin
from firebase_admin import credentials, firestore, auth
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Initialize Firebase Admin SDK
def initialize_firebase():
    """Initialize Firebase with service account credentials."""
    try:
        # Check if already initialized
        if not firebase_admin._apps:
            # Try to get credentials from environment variable (JSON string)
            cred_json = os.environ.get('FIREBASE_CREDENTIALS')
            
            if cred_json:
                import json
                cred_dict = json.loads(cred_json)
                cred = credentials.Certificate(cred_dict)
                logger.info("Using Firebase credentials from environment variable")
            else:
                # Try to load from file
                cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'firebase-credentials.json')
                if os.path.exists(cred_path):
                    cred = credentials.Certificate(cred_path)
                    logger.info(f"Using Firebase credentials from file: {cred_path}")
                else:
                    logger.error("Firebase credentials not found. Will use SQLite fallback.")
                    raise ValueError("Firebase credentials not configured")
            
            firebase_admin.initialize_app(cred)
            logger.info("Firebase initialized successfully")
        
        db_client = firestore.client()
        # Test the connection with a simple operation
        try:
            # Try to access collections to verify credentials work
            list(db_client.collections())
            logger.info("Firebase connection verified")
        except Exception as conn_error:
            logger.error(f"Firebase connection test failed: {conn_error}")
            raise ValueError(f"Firebase credentials invalid or expired: {conn_error}")
        
        return db_client
    
    except Exception as e:
        logger.error(f"Firebase initialization error: {e}")
        raise

# Get Firestore client
db = None
try:
    db = initialize_firebase()
except Exception as e:
    logger.error(f"Failed to initialize Firebase: {e}")
    db = None

def get_db():
    """Get Firestore database client."""
    global db
    if db is None:
        db = initialize_firebase()
    return db
