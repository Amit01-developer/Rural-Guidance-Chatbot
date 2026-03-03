# app.py - Complete Flask Backend for RuralChatBOT
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import traceback
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Enhanced logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import database functions
from database import init_db, add_user, get_user, add_message, get_user_messages, update_user_profile, get_user_stats, add_feedback

# Initialize database
try:
    init_db()
    logger.info("Firebase database initialized successfully")
except Exception as e:
    logger.error(f"Database initialization failed: {e}")
    raise

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'your_secure_secret_key_here')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_ai_response(message, language='hi'):
    """Get AI response using Google Gemini API with enhanced error handling."""
    try:
        import google.genai as genai
        api_key = os.environ.get('GENAI_API_KEY')
        
        if not api_key or api_key == 'YOUR_NEW_API_KEY_HERE':
            logger.warning("GENAI_API_KEY not set. Using fallback responses.")
            return get_fallback_response(message, language)
        
        # Configure the API
        client = genai.Client(api_key=api_key)
        
        # Enhanced prompts for rural education context
        if language == 'hi':
            prompt = f"""आप एक विशेषज्ञ शिक्षा सलाहकार हैं जो भारतीय ग्रामीण छात्रों की मदद करते हैं। 
            आपको निम्नलिखित विषयों में विशेषज्ञता है:
            - 10वीं और 12वीं के बाद के कोर्स विकल्प
            - भारतीय कॉलेज और विश्वविद्यालय
            - छात्रवृत्ति और वित्तीय सहायता
            - प्रतियोगी परीक्षाओं की तैयारी
            - करियर मार्गदर्शन
            - ऑनलाइन शिक्षा के अवसर
            
            सरल हिंदी में उत्तर दें और व्यावहारिक सुझाव दें।
            
            प्रश्न: {message}
            
            उत्तर:"""
        else:
            prompt = f"""You are an expert education counselor helping rural Indian students. 
            You specialize in:
            - Course options after 10th and 12th
            - Indian colleges and universities
            - Scholarships and financial aid
            - Competitive exam preparation
            - Career guidance
            - Online education opportunities
            
            Answer in simple English with practical advice.
            
            Question: {message}
            
            Answer:"""
        
        # Generate content with better parameters
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config={
                'temperature': 0.7,
                'max_output_tokens': 1000,
            }
        )
        
        if response and response.text:
            logger.info("Successfully received AI response")
            return response.text.strip()
        else:
            logger.warning("Empty response from AI. Using fallback.")
            return get_fallback_response(message, language)
            
    except ImportError:
        logger.warning("google.genai not installed. Using fallback.")
        return get_fallback_response(message, language)
    except Exception as e:
        logger.error(f"Gemini API Error: {str(e)}")
        logger.error("Full traceback:\n" + traceback.format_exc())
        return get_fallback_response(message, language)

def get_fallback_response(message, language='hi'):
    """Enhanced fallback responses for education-focused chatbot."""
    message_lower = (message or "").lower()
    
    if language == 'hi':
        responses = {
            'नमस्ते': 'नमस्ते! मैं आपका शिक्षा सलाहकार हूं। मैं आपकी करियर और शिक्षा संबंधी मदद कर सकता हूं। 🎓',
            'हेलो': 'नमस्ते! मैं आपकी शिक्षा और करियर मार्गदर्शन में मदद करूंगा। 📚',
            '10': '10वीं के बाद आपके पास Science, Commerce, Arts streams के विकल्प हैं। आप किस क्षेत्र में रुचि रखते हैं? 🔬📊🎨',
            '12': '12वीं के बाद Engineering, Medical, Law, Commerce जैसे कई कोर्स हैं। आपका stream क्या है? 🎯',
            'इंजीनियरिंग': 'Engineering के लिए JEE Main/Advanced की तैयारी करें। IIT, NIT जैसे अच्छे कॉलेज हैं। 🏗️',
            'मेडिकल': 'Medical के लिए NEET की तैयारी जरूरी है। AIIMS, Government Medical Colleges बेहतरीन हैं। 🏥',
            'छात्रवृत्ति': 'National Scholarship Portal पर कई scholarships हैं। Merit और Need-based दोनों मिलती हैं। 💰',
            'कॉलेज': 'भारत में IIT, NIT, DU, BHU जैसे top colleges हैं। आप कौन सा course करना चाहते हैं? 🏛️',
            'default': 'मैं आपकी शिक्षा और करियर संबंधी मदद करने के लिए यहां हूं। कृपया अपना प्रश्न विस्तार से पूछें। 🤝'
        }
    else:
        responses = {
            'hello': 'Hello! I\'m your education counselor. I can help with career and education guidance. 🎓',
            '10th': 'After 10th, you can choose Science, Commerce, or Arts streams. What interests you? 🔬📊🎨',
            '12th': 'After 12th, there are many options like Engineering, Medical, Law, Commerce. What\'s your stream? 🎯',
            'engineering': 'For Engineering, prepare for JEE Main/Advanced. IITs and NITs are excellent choices. 🏗️',
            'medical': 'For Medical, NEET preparation is essential. AIIMS and Government Medical Colleges are great. 🏥',
            'scholarship': 'Check National Scholarship Portal for various scholarships. Both merit and need-based available. 💰',
            'college': 'India has top colleges like IITs, NITs, DU, BHU. Which course are you interested in? 🏛️',
            'default': 'I\'m here to help with your education and career questions. Please ask me anything! 🤝'
        }
    
    # Check for keywords in the message
    for keyword, response in responses.items():
        if keyword != 'default' and keyword in message_lower:
            return response
    
    return responses['default']

# Simple health check
@app.route('/ping')
def ping():
    return jsonify({'status': 'ok', 'time': datetime.utcnow().isoformat() + 'Z'})

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('chat'))
    return redirect(url_for('login'))

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/chat')
def chat():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('chat.html')

# (All API routes same as before)...
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    if not name or not email or not password:
        return jsonify({'success': False, 'message': 'सभी फील्ड भरें / Fill all fields'})
    if get_user(email):
        return jsonify({'success': False, 'message': 'यह ईमेल पहले से मौजूद है / Email already exists'})
    hashed_password = generate_password_hash(password)
    user_id = add_user(name, email, hashed_password)
    return jsonify({'success': True, 'message': 'पंजीकरण सफल / Registration successful'})

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    user = get_user(email)
    if user and check_password_hash(user[3], password):
        session['user_id'] = user[0]
        session['user_name'] = user[1]
        session['user_email'] = user[2]
        return jsonify({'success': True, 'message': 'लॉगिन सफल / Login successful'})
    return jsonify({'success': False, 'message': 'गलत ईमेल या पासवर्ड / Invalid credentials'})

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """Enhanced chat API with better error handling and features."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    data = request.json
    user_message = data.get('message', '').strip()
    language = data.get('language', 'hi')
    
    if not user_message:
        return jsonify({'success': False, 'message': 'Message cannot be empty'})
    
    try:
        # Get AI response
        bot_response = get_ai_response(user_message, language)
        
        # Save to database
        message_id = add_message(
            session['user_id'], 
            user_message, 
            bot_response, 
            language, 
            session.get('session_id')
        )
        
        return jsonify({
            'success': True, 
            'response': bot_response,
            'message_id': message_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error("Chat Error:\n" + traceback.format_exc())
        return jsonify({
            'success': False, 
            'message': f'Sorry, I encountered an error. Please try again.',
            'error_type': 'chat_error'
        })

@app.route('/api/feedback', methods=['POST'])
def api_feedback():
    """Add feedback for a message."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    data = request.json
    message_id = data.get('message_id')
    rating = data.get('rating')
    feedback_text = data.get('feedback_text', '')
    
    if not message_id or not rating:
        return jsonify({'success': False, 'message': 'Message ID and rating required'})
    
    try:
        add_feedback(session['user_id'], message_id, rating, feedback_text)
        return jsonify({'success': True, 'message': 'Feedback saved successfully'})
    except Exception as e:
        logger.error(f"Feedback Error: {e}")
        return jsonify({'success': False, 'message': 'Failed to save feedback'})

@app.route('/api/user/stats', methods=['GET'])
def api_user_stats():
    """Get user statistics."""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        stats = get_user_stats(session['user_id'])
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        logger.error(f"Stats Error: {e}")
        return jsonify({'success': False, 'message': 'Failed to get stats'})

@app.route('/api/upload', methods=['POST'])
def api_upload():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file uploaded'})
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'})
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return jsonify({'success': True, 'message': 'File uploaded successfully', 'filename': filename, 'filepath': filepath})
    return jsonify({'success': False, 'message': 'Invalid file type'})

@app.route('/api/profile', methods=['GET'])
def api_get_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    user = get_user(session['user_email'])
    return jsonify({'success': True, 'profile': {'name': user[1], 'email': user[2], 'created_at': user[4]}})

@app.route('/api/profile', methods=['POST'])
def api_update_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    data = request.json
    name = data.get('name')
    if name:
        update_user_profile(session['user_id'], name)
        session['user_name'] = name
        return jsonify({'success': True, 'message': 'Profile updated'})
    return jsonify({'success': False, 'message': 'Invalid data'})

@app.route('/api/messages', methods=['GET'])
def api_get_messages():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    messages = get_user_messages(session['user_id'])
    return jsonify({'success': True, 'messages': messages})

if __name__ == '__main__':
    # make upload folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    # host/port via env or defaults (0.0.0.0 for production)
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', os.environ.get('FLASK_PORT', '5000')))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    logger.info(f"Starting app on {host}:{port}")
    app.run(debug=debug, host=host, port=port)
