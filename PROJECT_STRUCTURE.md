# Project Structure & Component Guide

## Complete Project Layout

```
Magsaysay_FAQchatbot/
│
├── 📁 backend/
│   ├── main.py                    # FastAPI application entry point
│   ├── database.py                # SQLAlchemy database configuration
│   ├── models.py                  # ORM models (User, Document, Question, etc.)
│   ├── document_processor.py      # PyMuPDF + ChromaDB integration
│   ├── rag_chatbot.py            # RAG pipeline with OpenAI API
│   ├── requirements.txt           # Python dependencies
│   ├── .env.example              # Environment variables template
│   └── venv/                      # Virtual environment (auto-created)
│
├── 📁 frontend/
│   ├── index.html                # Main chatbot interface
│   ├── styles.css                # Responsive styling (800+ lines)
│   └── script.js                 # Frontend logic & API integration
│
├── 📁 documents/
│   └── pdfs/                     # Academy PDF documents folder
│
├── 📁 chroma_data/               # ChromaDB vector store (auto-created)
│
├── 📄 README.md                  # Complete documentation
├── 📄 QUICKSTART.md              # Quick setup guide
├── 📄 PROJECT_STRUCTURE.md       # This file
├── 📄 setup.sh                   # Linux/macOS setup script
├── 📄 setup.bat                  # Windows setup script
└── 📄 .gitignore                 # Git ignore patterns

```

## Component Details

### 🔧 Backend Components

#### `main.py` - FastAPI Application
**Purpose:** Main application server  
**Key Features:**
- FastAPI app initialization
- CORS middleware configuration
- Health check endpoint (`/health`)
- Root endpoint (`/`)
- Static file mounting for frontend

**Future Additions:**
- Authentication routes
- Chat routes
- Document management routes
- FAQ routes
- Feedback routes

#### `database.py` - Database Configuration
**Purpose:** SQLAlchemy setup and database initialization  
**Includes:**
- Engine creation (SQLite by default)
- Session factory
- Base class for models
- `get_db()` dependency for FastAPI
- `init_db()` function for table creation

#### `models.py` - ORM Models
**Database Tables:**
1. **User** - User accounts and roles
   - id, name, email, password_hash, role, created_at, is_active
   - Relationships: questions, feedback_items, chat_history

2. **Document** - Academy documents
   - id, title, filename, content, file_path, uploaded_by, uploaded_at
   - Relationships: uploaded by User

3. **Question** - User questions
   - id, user_id, question_text, ai_response, source_documents, created_at
   - Relationships: user, feedback

4. **ChatHistory** - Conversation records
   - id, user_id, session_id, role, message, created_at
   - Relationships: user

5. **Feedback** - User feedback on responses
   - id, user_id, question_id, rating, comment, created_at
   - Relationships: user, question

#### `document_processor.py` - Document Processing & ChromaDB
**Purpose:** Extract PDFs and manage vector embeddings  
**Key Classes:** `DocumentProcessor`

**Methods:**
- `extract_text_from_pdf()` - Extract text using PyMuPDF
- `split_text_into_chunks()` - Split text into 500-char chunks
- `process_document()` - Full pipeline: extract → chunk → embed → store
- `search_knowledge_base()` - Semantic search in ChromaDB
- `remove_document()` - Delete documents from ChromaDB

**Workflow:**
```
PDF File
   ↓
[PyMuPDF] Extract Text
   ↓
[Chunking] Split into 500-char sections
   ↓
[ChromaDB] Create embeddings & store
   ↓
Ready for RAG queries
```

#### `rag_chatbot.py` - RAG Pipeline & AI Integration
**Purpose:** Retrieve context and generate AI responses  
**Key Class:** `RAGChatbot`

**RAG Pipeline:**
```
User Question
   ↓
[ChromaDB] Retrieve relevant document chunks
   ↓
[Context Building] Combine chunks with metadata
   ↓
[OpenAI] Send context + question to GPT-3.5-turbo
   ↓
[AI Response] Generate grounded answer
   ↓
Cadet sees response with sources
```

**Methods:**
- `retrieve_context()` - Get relevant documents from ChromaDB
- `generate_response()` - Call OpenAI API with context
- `answer_question()` - End-to-end RAG pipeline

**System Prompt Behavior:**
- Uses academy documents as primary source
- Refuses to make up information
- References document sources
- Provides clear, concise answers

### 🎨 Frontend Components

#### `index.html` - Main Interface
**Structure:**
- Navigation bar with title and user menu
- Sidebar with navigation links
- Main content area with sections
- Chat section (default)
- FAQ section
- Documents section
- Feedback section
- Admin section (admin-only)
- Auth modal for login
- Loading indicator

**Key Elements:**
- Chat message area with scroll
- Input field with send button
- Suggested questions grid
- FAQ list display
- Document cards
- Feedback form with star rating

#### `styles.css` - Responsive Design
**Features:**
- Modern gradient color scheme (purple/blue)
- Responsive flex layout
- Mobile-first design
- Smooth animations and transitions
- Dark sidebar navigation
- Chat bubble styling (different for user/assistant)
- Loading spinner
- Modal overlays

**Breakpoints:**
- Desktop: Full sidebar + content
- Tablet/Mobile: Stacked layout, horizontal nav

#### `script.js` - Frontend Logic
**API Base URL:** `http://localhost:8000/api`

**Key Functions:**

**Chat:**
- `sendQuestion()` - Send to backend, get AI response
- `addChatMessage()` - Display message in chat
- `clearConversation()` - Clear chat history
- `loadSuggestedQuestions()` - Load FAQ suggestions

**Navigation:**
- `navigateTo()` - Switch between sections
- Lazy load content for each section

**FAQs:**
- `loadFAQs()` - Fetch and display FAQs

**Documents:**
- `loadDocuments()` - List available documents
- `viewDocument()` - Download/view PDF

**Feedback:**
- `loadFeedbackForm()` - Show feedback UI
- `setRating()` - Handle star rating
- `submitFeedback()` - Send feedback to backend

**Authentication:**
- `showAuthModal()` - Display login form
- `handleAuth()` - Process login request
- `loadUserData()` - Load user info
- `logout()` - Clear session

**Utilities:**
- `escapeHtml()` - Prevent XSS
- `generateSessionId()` - Create session
- `formatFileSize()` - Format file sizes
- `saveToHistory()` - Save chat locally

## API Endpoint Structure (To Be Implemented)

```
/api/
├── /auth/
│   ├── POST /login
│   ├── POST /register
│   └── POST /logout
├── /chat/
│   ├── POST /ask
│   ├── GET /history
│   └── GET /suggested-questions
├── /documents/
│   ├── POST /upload
│   ├── GET /list
│   ├── GET /{id}/download
│   └── DELETE /{id}
├── /faq/
│   └── GET /list
└── /feedback/
    ├── POST /submit
    └── GET /list (admin)
```

## Data Flow Diagram

```
┌─────────────┐
│   Cadet     │
│   User      │
└──────┬──────┘
       │
       │ Question
       ▼
┌────────────────────────────────────┐
│        Frontend (JavaScript)        │
│  - HTML/CSS UI                      │
│  - Send question to backend         │
│  - Display responses                │
└──────┬───────────────────────────────┘
       │ HTTP Request (JSON)
       │ POST /api/chat/ask
       ▼
┌────────────────────────────────────┐
│         Backend (FastAPI)           │
│  - Process request                  │
│  - Validate user                    │
│  - Call RAG pipeline                │
└──────┬───────────────────────────────┘
       │
       ├─────────────────────────────┐
       │                             │
       ▼                             ▼
┌──────────────────┐      ┌──────────────────┐
│    ChromaDB      │      │   OpenAI API     │
│ - Search query   │      │ - Generate       │
│ - Retrieve docs  │      │   response       │
│ - Return chunks  │      │ - Return answer  │
└──────────────────┘      └──────────────────┘
       │                             │
       └──────────────┬──────────────┘
                      │
                      │ Combined Response
                      ▼
             ┌────────────────────┐
             │   FastAPI Response │
             │   - Answer         │
             │   - Sources        │
             │   - Metadata       │
             └────────┬───────────┘
                      │ JSON
                      ▼
           ┌─────────────────────┐
           │    Frontend Cache   │
           │    & Display        │
           │                     │
           │  [Cadet sees        │
           │   formatted answer] │
           └─────────────────────┘
```

## Configuration Files

### `.env` - Environment Variables
```
OPENAI_API_KEY=sk-...
DATABASE_URL=sqlite:///./faqchatbot.db
JWT_SECRET_KEY=your-secret
CHROMA_DB_PATH=./chroma_data
FRONTEND_URL=http://localhost:3000
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

### `.gitignore` - Git Ignore Patterns
Includes patterns for:
- Python virtual environments
- Database files
- ChromaDB data
- Environment files
- IDE files
- Logs
- Node modules
- PDF documents

## Setup & Deployment

### Development Environment
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py

# Frontend (new terminal)
cd frontend
python -m http.server 3000
```

### Deployment Considerations
- Use gunicorn for production FastAPI
- Deploy frontend to CDN or static hosting
- Use environment variables for sensitive data
- Implement proper authentication/JWT
- Add rate limiting
- Enable logging and monitoring
- Use PostgreSQL instead of SQLite
- Set up automatic backups

## Testing Strategy

**Backend Testing:**
- Unit tests for document_processor
- Unit tests for rag_chatbot
- Integration tests for API endpoints
- Mock OpenAI API calls

**Frontend Testing:**
- Unit tests for script.js functions
- Integration tests for API calls
- UI/UX testing

---

**Last Updated:** August 2026
