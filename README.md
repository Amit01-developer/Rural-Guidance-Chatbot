# 🌾 AI Rural Chatbot - शिक्षा मार्गदर्शन

A comprehensive AI-powered educational guidance platform designed specifically for rural India, supporting both Hindi and English languages.

## ✨ Features

- **🤖 AI-Powered Chat**: Intelligent responses using Google Gemini AI
- **🌐 Bilingual Support**: Hindi and English language support
- **🎤 Voice Input**: Speech-to-text functionality
- **📁 File Upload**: Support for document uploads
- **👤 User Management**: Registration, login, and profile management
- **📱 Responsive Design**: Works on desktop and mobile devices
- **🎓 Educational Focus**: Specialized for educational guidance and career counseling

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Internet connection for AI features

### Installation & Setup

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd RuralChatBOT
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   - Copy `.env` file and update with your Google AI API key:
   ```
   GENAI_API_KEY=your_google_ai_api_key_here
   FLASK_HOST=127.0.0.1
   FLASK_PORT=5000
   FLASK_SECRET=your_secret_key_here
   ```

4. **Run the application**
   
   **Option A: Using Python directly**
   ```bash
   python app.py
   ```
   
   **Option B: Using batch file (Windows)**
   ```bash
   run.bat
   ```
   
   **Option C: Using PowerShell (Windows)**
   ```powershell
   .\run.ps1
   ```

5. **Access the application**
   - Open your browser and go to: `http://127.0.0.1:5000`

## 🎯 Usage

### First Time Setup
1. Register a new account using the registration form
2. Login with your credentials
3. Start chatting with the AI assistant

### Features Overview
- **Quick Actions**: Use predefined buttons for common questions
- **Voice Input**: Click the microphone button to speak your question
- **File Upload**: Upload documents for analysis
- **Language Toggle**: Switch between Hindi and English
- **Profile Management**: Update your profile information

## 🛠 Technical Details

### Project Structure
```
RuralChatBOT/
├── app.py                 # Main Flask application
├── database.py           # Database operations
├── requirements.txt      # Python dependencies
├── .env                 # Environment variables
├── templates/           # HTML templates
│   ├── login.html
│   ├── register.html
│   └── chat.html
├── static/             # Static files
│   ├── css/
│   ├── js/
│   └── uploads/
└── Model/              # ML model files
    ├── app.py
    ├── dataset.csv
    └── requirements.txt
```

### Dependencies
- **Flask**: Web framework
- **SQLite**: Database
- **Google GenAI**: AI responses
- **Werkzeug**: Security utilities

### Database Schema
- **Users**: id, name, email, password, created_at
- **Messages**: id, user_id, user_message, bot_response, created_at

## 🔧 Configuration

### Environment Variables
- `GENAI_API_KEY`: Your Google AI API key
- `FLASK_HOST`: Server host (default: 127.0.0.1)
- `FLASK_PORT`: Server port (default: 5000)
- `FLASK_SECRET`: Secret key for sessions

### Getting Google AI API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key to your `.env` file

## 🚨 Troubleshooting

### Common Issues

1. **Import Error for google.genai**
   ```bash
   pip install google-genai
   ```

2. **Database not found**
   - The app will automatically create `chatbot.db` on first run

3. **Port already in use**
   - Change the port in `.env` file or kill the existing process

4. **API Key not working**
   - Verify your Google AI API key is correct
   - Check if you have sufficient quota

### Fresh Installation
If you encounter issues, clear cache and reinstall:
```bash
# Remove cache files
del chatbot.db
rmdir /s /q __pycache__

# Reinstall dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

## 🎨 Customization

### Adding New Features
- Modify `app.py` for backend functionality
- Update templates in `templates/` for frontend changes
- Add CSS styles in `static/css/style.css`
- Extend JavaScript functionality in `static/js/script.js`

### Language Support
- Fallback responses are defined in `get_fallback_response()` function
- Add new language support by extending the language detection logic

## 📝 API Endpoints

- `GET /`: Home page (redirects to login)
- `GET /login`: Login page
- `GET /register`: Registration page
- `GET /chat`: Chat interface
- `POST /api/register`: User registration
- `POST /api/login`: User login
- `POST /api/logout`: User logout
- `POST /api/chat`: Send message to AI
- `POST /api/upload`: File upload
- `GET /api/profile`: Get user profile
- `POST /api/profile`: Update user profile
- `GET /api/messages`: Get user message history

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section above
- Ensure all dependencies are properly installed

---

**Made with ❤️ for Rural India's Educational Development**