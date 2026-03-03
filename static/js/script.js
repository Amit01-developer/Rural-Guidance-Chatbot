// Enhanced JavaScript for RuralChatBOT
class ChatBot {
    constructor() {
        this.isRecording = false;
        this.currentLanguage = 'hi';
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupSpeechRecognition();
        this.loadChatHistory();
    }

    setupEventListeners() {
        // Send message on button click
        const sendBtn = document.getElementById('sendButton');
        if (sendBtn) {
            sendBtn.addEventListener('click', () => this.sendMessage());
        }

        // Send message on Enter key
        const userInput = document.getElementById('userInput');
        if (userInput) {
            userInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.sendMessage();
                }
            });
        }

        // Voice input button
        const voiceBtn = document.getElementById('voiceInputBtn');
        if (voiceBtn) {
            voiceBtn.addEventListener('click', () => this.toggleVoiceInput());
        }

        // Quick action buttons
        const quickBtns = document.querySelectorAll('.quick-btn');
        quickBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const message = btn.getAttribute('data-msg');
                if (message) {
                    document.getElementById('userInput').value = message;
                    this.sendMessage();
                }
            });
        });

        // Language toggle
        const langToggle = document.getElementById('langToggle');
        if (langToggle) {
            langToggle.addEventListener('click', () => this.toggleLanguage());
        }

        // File upload
        const fileInput = document.getElementById('fileInput');
        if (fileInput) {
            fileInput.addEventListener('change', (e) => this.handleFileUpload(e));
        }
    }

    setupSpeechRecognition() {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = this.currentLanguage === 'hi' ? 'hi-IN' : 'en-US';

            this.recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                document.getElementById('userInput').value = transcript;
                this.showNotification('✅ आपका संदेश तैयार किया गया', 'success');
            };

            this.recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                this.showNotification('❌ आवाज पहचानने में समस्या', 'error');
            };

            this.recognition.onend = () => {
                this.isRecording = false;
                this.updateVoiceButton();
            };
        }
    }

    async sendMessage() {
        const userInput = document.getElementById('userInput');
        const message = userInput.value.trim();

        if (!message) {
            this.showNotification('कृपया कोई संदेश लिखें', 'warning');
            return;
        }

        // Add user message to chat
        this.addMessage(message, 'user');
        userInput.value = '';

        // Show typing indicator
        this.showTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    language: this.currentLanguage
                })
            });

            const data = await response.json();
            this.hideTypingIndicator();

            if (data.success) {
                this.addMessage(data.response, 'bot', data.message_id);
                this.speakResponse(data.response);
            } else {
                this.addMessage('माफ करें, कुछ समस्या हुई है। कृपया दोबारा कोशिश करें।', 'bot');
                this.showNotification(data.message || 'Error occurred', 'error');
            }
        } catch (error) {
            console.error('Chat error:', error);
            this.hideTypingIndicator();
            this.addMessage('कनेक्शन में समस्या है। कृपया दोबारा कोशिश करें।', 'bot');
            this.showNotification('कनेक्शन एरर', 'error');
        }
    }

    addMessage(text, sender, messageId = null) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = sender === 'bot' ? '🤖' : '👤';

        const content = document.createElement('div');
        content.className = 'message-content';

        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';
        bubble.innerHTML = this.formatMessage(text);

        const time = document.createElement('span');
        time.className = 'message-time';
        time.textContent = this.getCurrentTime();

        content.appendChild(bubble);
        content.appendChild(time);

        // Add feedback buttons for bot messages
        if (sender === 'bot' && messageId) {
            const feedbackDiv = this.createFeedbackButtons(messageId);
            content.appendChild(feedbackDiv);
        }

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);

        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            chatMessages.insertBefore(messageDiv, typingIndicator);
        } else {
            chatMessages.appendChild(messageDiv);
        }

        this.scrollToBottom();
    }

    createFeedbackButtons(messageId) {
        const feedbackDiv = document.createElement('div');
        feedbackDiv.className = 'feedback-buttons';
        feedbackDiv.style.marginTop = '10px';

        const thumbsUp = document.createElement('button');
        thumbsUp.innerHTML = '👍';
        thumbsUp.className = 'feedback-btn';
        thumbsUp.onclick = () => this.sendFeedback(messageId, 5);

        const thumbsDown = document.createElement('button');
        thumbsDown.innerHTML = '👎';
        thumbsDown.className = 'feedback-btn';
        thumbsDown.onclick = () => this.sendFeedback(messageId, 1);

        feedbackDiv.appendChild(thumbsUp);
        feedbackDiv.appendChild(thumbsDown);

        return feedbackDiv;
    }

    async sendFeedback(messageId, rating) {
        try {
            const response = await fetch('/api/feedback', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message_id: messageId,
                    rating: rating
                })
            });

            const data = await response.json();
            if (data.success) {
                this.showNotification('धन्यवाद! आपकी प्रतिक्रिया सहेजी गई', 'success');
            }
        } catch (error) {
            console.error('Feedback error:', error);
        }
    }

    formatMessage(text) {
        // Convert newlines to <br> tags
        return text.replace(/\n/g, '<br>');
    }

    getCurrentTime() {
        const now = new Date();
        return `${now.getHours()}:${now.getMinutes().toString().padStart(2, '0')}`;
    }

    showTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.style.display = 'block';
            this.scrollToBottom();
        }
    }

    hideTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.style.display = 'none';
        }
    }

    scrollToBottom() {
        const chatMessages = document.getElementById('chatMessages');
        if (chatMessages) {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    }

    toggleVoiceInput() {
        if (!this.recognition) {
            this.showNotification('आपका ब्राउज़र वॉइस रिकॉर्डिंग सपोर्ट नहीं करता', 'error');
            return;
        }

        if (this.isRecording) {
            this.recognition.stop();
            this.isRecording = false;
        } else {
            this.recognition.start();
            this.isRecording = true;
            this.showNotification('🎤 बोलिए...', 'info');
        }

        this.updateVoiceButton();
    }

    updateVoiceButton() {
        const voiceBtn = document.getElementById('voiceInputBtn');
        if (voiceBtn) {
            if (this.isRecording) {
                voiceBtn.classList.add('recording');
                voiceBtn.innerHTML = '<i class="fas fa-stop"></i>';
            } else {
                voiceBtn.classList.remove('recording');
                voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
            }
        }
    }

    toggleLanguage() {
        this.currentLanguage = this.currentLanguage === 'hi' ? 'en' : 'hi';
        
        const langText = document.getElementById('langText');
        if (langText) {
            langText.textContent = this.currentLanguage === 'hi' ? 'हिं' : 'EN';
        }

        // Update speech recognition language
        if (this.recognition) {
            this.recognition.lang = this.currentLanguage === 'hi' ? 'hi-IN' : 'en-US';
        }

        // Update placeholder text
        const userInput = document.getElementById('userInput');
        if (userInput) {
            userInput.placeholder = this.currentLanguage === 'hi' 
                ? 'अपना सवाल यहाँ लिखें...' 
                : 'Type your question here...';
        }

        this.showNotification(
            this.currentLanguage === 'hi' ? 'भाषा हिंदी पर सेट' : 'Language set to English',
            'success'
        );
    }

    speakResponse(text) {
        if (this.synthesis && this.synthesis.speaking) {
            this.synthesis.cancel();
        }

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = this.currentLanguage === 'hi' ? 'hi-IN' : 'en-US';
        utterance.rate = 0.8;
        utterance.pitch = 1;

        // Find appropriate voice
        const voices = this.synthesis.getVoices();
        const voice = voices.find(v => v.lang.startsWith(this.currentLanguage === 'hi' ? 'hi' : 'en'));
        if (voice) {
            utterance.voice = voice;
        }

        this.synthesis.speak(utterance);
    }

    async handleFileUpload(event) {
        const file = event.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            if (data.success) {
                this.showNotification(`फ़ाइल अपलोड हुई: ${file.name}`, 'success');
                // You can add logic here to handle the uploaded file
            } else {
                this.showNotification(data.message || 'फ़ाइल अपलोड नहीं हुई', 'error');
            }
        } catch (error) {
            console.error('Upload error:', error);
            this.showNotification('फ़ाइल अपलोड में समस्या', 'error');
        }
    }

    async loadChatHistory() {
        try {
            const response = await fetch('/api/messages');
            const data = await response.json();
            
            if (data.success && data.messages) {
                // Load recent messages (reverse order since they come newest first)
                data.messages.reverse().slice(-10).forEach(msg => {
                    this.addMessage(msg.user_message, 'user');
                    this.addMessage(msg.bot_response, 'bot');
                });
            }
        } catch (error) {
            console.error('Error loading chat history:', error);
        }
    }

    showNotification(message, type = 'info') {
        const notification = document.getElementById('notification');
        if (notification) {
            notification.textContent = message;
            notification.className = `notification ${type}`;
            notification.style.display = 'block';

            setTimeout(() => {
                notification.style.display = 'none';
            }, 3000);
        } else {
            // Fallback to console if notification element doesn't exist
            console.log(`${type.toUpperCase()}: ${message}`);
        }
    }

    // Utility function for logout
    async logout() {
        try {
            const response = await fetch('/api/logout', {
                method: 'POST'
            });
            
            const data = await response.json();
            if (data.success) {
                window.location.href = '/login';
            }
        } catch (error) {
            console.error('Logout error:', error);
            window.location.href = '/login';
        }
    }
}

// Initialize the chatbot when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.chatBot = new ChatBot();
    
    // Add smooth scrolling for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

// Global functions for backward compatibility
function toggleLanguage() {
    if (window.chatBot) {
        window.chatBot.toggleLanguage();
    }
}

function toggleVoice() {
    if (window.chatBot) {
        window.chatBot.toggleVoiceInput();
    }
}

function logout() {
    if (window.chatBot) {
        window.chatBot.logout();
    }
}

function uploadFile(event) {
    if (window.chatBot) {
        window.chatBot.handleFileUpload(event);
    }
}

function showToast(message, type = 'info') {
    if (window.chatBot) {
        window.chatBot.showNotification(message, type);
    }
}