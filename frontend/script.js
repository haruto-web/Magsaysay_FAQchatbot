// Configuration
const API_BASE_URL = 'http://localhost:8000/api';
const WS_BASE_URL = 'ws://localhost:8000/ws';

// State
let currentUser = null;
let currentSession = null;
let currentFeedbackQuestionId = null;
let authMode = 'login';

document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
});

function initializeApp() {
    const token = localStorage.getItem('token');
    if (!token) {
        showLandingPage();
    } else {
        enterApp();
    }
}

function setupEventListeners() {
    // Chat
    document.getElementById('sendBtn').addEventListener('click', sendQuestion);
    document.getElementById('questionInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendQuestion();
    });
    document.getElementById('clearBtn').addEventListener('click', clearConversation);

    // Navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            navigateTo(link.dataset.page);
        });
    });

    // Logout
    document.getElementById('logoutBtn').addEventListener('click', logout);

    // Landing page
    document.getElementById('getStartedBtn').addEventListener('click', () => {
        setAuthMode('register');
        showAuthModal();
    });
    document.getElementById('directLoginBtn').addEventListener('click', () => {
        setAuthMode('login');
        showAuthModal();
    });

    // Auth modal
    document.getElementById('authForm').addEventListener('submit', handleAuth);
    document.getElementById('closeAuthModal').addEventListener('click', hideAuthModal);
    document.getElementById('authModal').addEventListener('click', (e) => {
        if (e.target.id === 'authModal') hideAuthModal();
    });
    document.getElementById('loginTab').addEventListener('click', () => setAuthMode('login'));
    document.getElementById('registerTab').addEventListener('click', () => setAuthMode('register'));

    // Feedback
    document.getElementById('feedbackForm').addEventListener('submit', submitFeedback);
    document.querySelectorAll('.star').forEach(star => {
        star.addEventListener('click', () => setRating(star.dataset.value));
    });
}

// ===== CHAT FUNCTIONALITY =====
async function sendQuestion() {
    const input = document.getElementById('questionInput');
    const question = input.value.trim();

    if (!question) return;

    // Add user message to chat
    addChatMessage('user', question);
    input.value = '';

    // Show loading indicator
    showLoadingIndicator(true);

    try {
        // Send question to backend
        const response = await fetch(`${API_BASE_URL}/chat/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({
                question: question,
                session_id: currentSession
            })
        });

        const data = await response.json();

        if (data.success) {
            // Add AI response to chat
            addChatMessage('assistant', data.answer, data.sources);
            currentFeedbackQuestionId = data.question_id;

            // Save to history
            saveToHistory('user', question);
            saveToHistory('assistant', data.answer);
        } else {
            addChatMessage('assistant', `Error: ${data.error}`);
        }
    } catch (error) {
        console.error('Error sending question:', error);
        addChatMessage('assistant', 'Sorry, there was an error processing your question. Please try again.');
    } finally {
        showLoadingIndicator(false);
    }
}

function addChatMessage(role, content, sources = null) {
    const chatMessages = document.getElementById('chatMessages');
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${role}`;

    let html = `<div class="bubble-content">${escapeHtml(content)}`;

    if (sources && sources.length > 0) {
        html += '<div class="bubble-sources">';
        sources.forEach(source => {
            html += `<span>📚 ${escapeHtml(source.title)}</span>`;
        });
        html += '</div>';
    }

    html += '</div>';
    bubble.innerHTML = html;

    chatMessages.appendChild(bubble);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function clearConversation() {
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.innerHTML = `
        <div class="welcome-message">
            <h2>Welcome to the Academy FAQ Chatbot</h2>
            <p>Ask any questions about academy rules, procedures, handbooks, and schedules!</p>
        </div>
    `;
    document.getElementById('questionInput').value = '';
}

async function loadSuggestedQuestions() {
    try {
        const response = await fetch(`${API_BASE_URL}/chat/suggested-questions`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        const data = await response.json();

        if (data.success) {
            const container = document.getElementById('suggestedQuestionsContainer');
            container.innerHTML = '';

            data.questions.forEach(q => {
                const btn = document.createElement('button');
                btn.className = 'suggestion-btn';
                btn.textContent = q;
                btn.addEventListener('click', () => {
                    document.getElementById('questionInput').value = q;
                    sendQuestion();
                });
                container.appendChild(btn);
            });
        }
    } catch (error) {
        console.error('Error loading suggested questions:', error);
    }
}

// ===== NAVIGATION =====
function navigateTo(page) {
    // Hide all sections
    document.querySelectorAll('[id$="Section"]').forEach(section => {
        section.classList.remove('active-section');
    });

    // Update nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });

    // Show selected section
    document.getElementById(`${page}Section`).classList.add('active-section');

    // Update nav link
    document.querySelector(`[data-page="${page}"]`).classList.add('active');

    // Load content
    if (page === 'faqs') loadFAQs();
    if (page === 'documents') loadDocuments();
    if (page === 'feedback') loadFeedbackForm();
    if (page === 'chat') {
        clearConversation();
        loadSuggestedQuestions();
    }
}

// ===== FAQ SECTION =====
async function loadFAQs() {
    try {
        const response = await fetch(`${API_BASE_URL}/faq/list`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        const data = await response.json();

        if (data.success) {
            const container = document.getElementById('faqContainer');
            container.innerHTML = '';

            data.faqs.forEach(faq => {
                const item = document.createElement('div');
                item.className = 'faq-item';
                item.innerHTML = `
                    <div class="faq-question">${escapeHtml(faq.question)}</div>
                    <div class="faq-answer">${escapeHtml(faq.answer)}</div>
                `;
                container.appendChild(item);
            });
        }
    } catch (error) {
        console.error('Error loading FAQs:', error);
    }
}

// ===== DOCUMENTS SECTION =====
async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents/list`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        const data = await response.json();

        if (data.success) {
            const container = document.getElementById('documentsContainer');
            container.innerHTML = '';

            data.documents.forEach(doc => {
                const card = document.createElement('div');
                card.className = 'document-card';
                card.innerHTML = `
                    <div class="document-title">📄 ${escapeHtml(doc.title)}</div>
                    <div class="document-info">
                        <p>Uploaded: ${new Date(doc.uploaded_at).toLocaleDateString()}</p>
                        <p>Size: ${formatFileSize(doc.file_size || 0)}</p>
                    </div>
                    <button class="document-btn" onclick="viewDocument(${doc.id})">View</button>
                `;
                container.appendChild(card);
            });
        }
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

async function viewDocument(docId) {
    try {
        const response = await fetch(`${API_BASE_URL}/documents/${docId}/download`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            window.open(url);
        }
    } catch (error) {
        console.error('Error downloading document:', error);
    }
}

// ===== FEEDBACK SECTION =====
function loadFeedbackForm() {
    if (!currentFeedbackQuestionId) {
        document.getElementById('feedbackQuestion').value = 'No recent question';
    }
}

function setRating(value) {
    document.querySelectorAll('.star').forEach((star, index) => {
        if (index < value) {
            star.classList.add('active');
        } else {
            star.classList.remove('active');
        }
    });
}

async function submitFeedback(e) {
    e.preventDefault();

    const rating = document.querySelectorAll('.star.active').length;
    const comment = document.getElementById('feedbackComment').value;

    if (!rating || !comment) {
        alert('Please provide a rating and comment');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/feedback/submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({
                question_id: currentFeedbackQuestionId,
                rating: rating,
                comment: comment
            })
        });

        const data = await response.json();

        if (data.success) {
            alert('Thank you for your feedback!');
            document.getElementById('feedbackForm').reset();
            document.querySelectorAll('.star').forEach(s => s.classList.remove('active'));
        } else {
            alert('Error submitting feedback');
        }
    } catch (error) {
        console.error('Error submitting feedback:', error);
        alert('Error submitting feedback');
    }
}

// ===== AUTHENTICATION =====
function showLandingPage() {
    document.getElementById('landingPage').classList.add('active-page');
    document.getElementById('appContainer').classList.add('hidden');
    hideAuthModal();
}

function hideLandingPage() {
    document.getElementById('landingPage').classList.remove('active-page');
    document.getElementById('appContainer').classList.remove('hidden');
}

function enterApp() {
    hideLandingPage();
    hideAuthModal();
    loadUserData();
    loadSuggestedQuestions();
    currentSession = currentSession || generateSessionId();
}

function showAuthModal() {
    clearAuthError();
    document.getElementById('authModal').classList.add('active');
    document.getElementById('authEmail').focus();
}

function hideAuthModal() {
    document.getElementById('authModal').classList.remove('active');
    document.getElementById('authForm').reset();
    clearAuthError();
}

function setAuthMode(mode) {
    authMode = mode;
    const isLogin = mode === 'login';

    document.getElementById('loginTab').classList.toggle('active', isLogin);
    document.getElementById('registerTab').classList.toggle('active', !isLogin);
    document.getElementById('authModalTitle').textContent = isLogin ? 'Welcome Back' : 'Create Account';
    document.getElementById('authSubmitBtn').textContent = isLogin ? 'Login' : 'Register';
    document.getElementById('authNameGroup').classList.toggle('hidden', isLogin);
    document.getElementById('authConfirmGroup').classList.toggle('hidden', isLogin);

    document.getElementById('authName').required = !isLogin;
    document.getElementById('authConfirmPassword').required = !isLogin;
    clearAuthError();
}

function showAuthError(message) {
    const errorEl = document.getElementById('authError');
    errorEl.textContent = message;
    errorEl.classList.remove('hidden');
}

function clearAuthError() {
    const errorEl = document.getElementById('authError');
    errorEl.textContent = '';
    errorEl.classList.add('hidden');
}

async function handleAuth(e) {
    e.preventDefault();
    clearAuthError();

    const email = document.getElementById('authEmail').value.trim();
    const password = document.getElementById('authPassword').value;
    const name = document.getElementById('authName').value.trim();
    const confirmPassword = document.getElementById('authConfirmPassword').value;

    if (!email || !password) {
        showAuthError('Please fill in all required fields.');
        return;
    }

    if (authMode === 'register') {
        if (!name) {
            showAuthError('Please enter your full name.');
            return;
        }
        if (password.length < 6) {
            showAuthError('Password must be at least 6 characters.');
            return;
        }
        if (password !== confirmPassword) {
            showAuthError('Passwords do not match.');
            return;
        }
    }

    const endpoint = authMode === 'login' ? 'login' : 'register';
    const payload = authMode === 'login'
        ? { email, password }
        : { name, email, password };

    try {
        const response = await fetch(`${API_BASE_URL}/auth/${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (data.success) {
            completeAuth(data.token, data.user);
            return;
        }

        showAuthError(data.message || 'Authentication failed. Please try again.');
    } catch (error) {
        // Demo fallback until backend auth is implemented
        console.warn('Auth API unavailable, using demo mode:', error);
        const demoUser = {
            name: authMode === 'register' ? name : email.split('@')[0],
            email,
            role: 'cadet'
        };
        completeAuth(`demo_token_${Date.now()}`, demoUser);
    }
}

function completeAuth(token, user) {
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(user));
    currentUser = user;
    currentSession = generateSessionId();
    enterApp();
    navigateTo('chat');
}

async function loadUserData() {
    const user = localStorage.getItem('user');
    if (user) {
        currentUser = JSON.parse(user);
        document.getElementById('userMenu').textContent = `👤 ${currentUser.name}`;

        // Show admin menu if user is admin
        if (currentUser.role === 'admin') {
            document.querySelector('[data-page="admin"]').style.display = 'block';
        }
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    currentUser = null;
    currentSession = null;
    clearConversation();
    setAuthMode('login');
    showLandingPage();
}

// ===== UTILITY FUNCTIONS =====
function showLoadingIndicator(show) {
    document.getElementById('loadingIndicator').style.display = show ? 'flex' : 'none';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function generateSessionId() {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

function saveToHistory(role, message) {
    // Save to local storage or backend
    const history = JSON.parse(localStorage.getItem('chatHistory') || '[]');
    history.push({
        role: role,
        message: message,
        timestamp: new Date().toISOString()
    });
    localStorage.setItem('chatHistory', JSON.stringify(history));
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}
