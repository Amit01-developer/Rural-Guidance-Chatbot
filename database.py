from datetime import datetime
import logging
from firebase_config import get_db

logger = logging.getLogger(__name__)

def init_db():
    """Initialize Firebase collections (no schema needed for Firestore)."""
    try:
        db = get_db()
        # Firestore is schemaless, but we can create indexes if needed
        # Collections will be created automatically when first document is added
        logger.info("Firebase Firestore initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Firebase initialization error: {e}")
        return False

def add_user(name, email, password, phone=None, location=None):
    """Add a new user to Firebase."""
    db = get_db()
    try:
        # Check if user already exists
        users_ref = db.collection('users')
        existing = users_ref.where('email', '==', email).limit(1).get()
        
        if len(list(existing)) > 0:
            logger.error(f"User with email {email} already exists")
            return None
        
        # Create new user
        user_data = {
            'name': name,
            'email': email,
            'password': password,
            'phone': phone,
            'location': location,
            'education_level': None,
            'interests': None,
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        doc_ref = users_ref.add(user_data)
        user_id = doc_ref[1].id
        logger.info(f"New user created with ID: {user_id}")
        return user_id
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        return None

def get_user(email):
    """Get user by email from Firebase."""
    db = get_db()
    try:
        users_ref = db.collection('users')
        users = users_ref.where('email', '==', email).limit(1).get()
        
        for user in users:
            user_data = user.to_dict()
            user_data['id'] = user.id
            # Return as tuple for backward compatibility with SQLite code
            return (
                user.id,
                user_data.get('name'),
                user_data.get('email'),
                user_data.get('password'),
                user_data.get('phone'),
                user_data.get('location'),
                user_data.get('education_level'),
                user_data.get('interests'),
                user_data.get('created_at'),
                user_data.get('updated_at')
            )
        return None
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        return None

def get_user_by_id(user_id):
    """Get user by ID from Firebase."""
    db = get_db()
    try:
        user_ref = db.collection('users').document(user_id)
        user = user_ref.get()
        
        if user.exists:
            user_data = user.to_dict()
            # Return as tuple for backward compatibility
            return (
                user.id,
                user_data.get('name'),
                user_data.get('email'),
                user_data.get('password'),
                user_data.get('phone'),
                user_data.get('location'),
                user_data.get('education_level'),
                user_data.get('interests'),
                user_data.get('created_at'),
                user_data.get('updated_at')
            )
        return None
    except Exception as e:
        logger.error(f"Error getting user by ID: {e}")
        return None

def update_user_profile(user_id, name=None, phone=None, location=None, education_level=None, interests=None):
    """Update user profile information in Firebase."""
    db = get_db()
    try:
        user_ref = db.collection('users').document(user_id)
        
        updates = {'updated_at': datetime.now()}
        
        if name:
            updates['name'] = name
        if phone:
            updates['phone'] = phone
        if location:
            updates['location'] = location
        if education_level:
            updates['education_level'] = education_level
        if interests:
            updates['interests'] = interests
        
        if len(updates) > 1:  # More than just updated_at
            user_ref.update(updates)
            logger.info(f"User profile updated for user ID: {user_id}")
    except Exception as e:
        logger.error(f"Error updating user profile: {e}")

def add_message(user_id, user_message, bot_response, language='hi', session_id=None):
    """Add a chat message to Firebase."""
    db = get_db()
    try:
        message_data = {
            'user_id': user_id,
            'user_message': user_message,
            'bot_response': bot_response,
            'language': language,
            'session_id': session_id,
            'created_at': datetime.now()
        }
        
        doc_ref = db.collection('messages').add(message_data)
        message_id = doc_ref[1].id
        return message_id
    except Exception as e:
        logger.error(f"Error adding message: {e}")
        return None

def get_user_messages(user_id, limit=50):
    """Get user's chat messages from Firebase."""
    db = get_db()
    try:
        messages_ref = db.collection('messages')
        query = messages_ref.where('user_id', '==', user_id).order_by('created_at', direction='DESCENDING').limit(limit)
        messages = query.get()
        
        result = []
        for msg in messages:
            msg_data = msg.to_dict()
            msg_data['id'] = msg.id
            result.append(msg_data)
        
        return result
    except Exception as e:
        logger.error(f"Error getting user messages: {e}")
        return []

def add_feedback(user_id, message_id, rating, feedback_text=None):
    """Add user feedback for a message to Firebase."""
    db = get_db()
    try:
        feedback_data = {
            'user_id': user_id,
            'message_id': message_id,
            'rating': rating,
            'feedback_text': feedback_text,
            'created_at': datetime.now()
        }
        
        db.collection('feedback').add(feedback_data)
        logger.info(f"Feedback added: User {user_id}, Rating {rating}")
    except Exception as e:
        logger.error(f"Error adding feedback: {e}")

def get_user_stats(user_id):
    """Get user statistics from Firebase."""
    db = get_db()
    try:
        # Get message count
        messages = db.collection('messages').where('user_id', '==', user_id).get()
        message_count = len(list(messages))
        
        # Get average rating
        feedbacks = db.collection('feedback').where('user_id', '==', user_id).get()
        ratings = [f.to_dict().get('rating', 0) for f in feedbacks]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        
        # Get join date
        user = db.collection('users').document(user_id).get()
        join_date = user.to_dict().get('created_at') if user.exists else None
        
        return {
            'message_count': message_count,
            'avg_rating': round(avg_rating, 1),
            'join_date': join_date
        }
    except Exception as e:
        logger.error(f"Error getting user stats: {e}")
        return {
            'message_count': 0,
            'avg_rating': 0,
            'join_date': None
        }