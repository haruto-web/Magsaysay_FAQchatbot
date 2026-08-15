# Magsaysay Academy FAQ Chatbot

An AI-powered FAQ chatbot system for the Magsaysay Academy that allows cadets to ask questions about academy rules, procedures, handbooks, and schedules.

## 🏗️ Architecture

```
Academy Documents → PyMuPDF → ChromaDB → AI (OpenAI) → FAQ Chatbot → Cadet
```

### Tech Stack

**Backend:**
- FastAPI (Python)
- SQLite Database
- ChromaDB (Vector Database for embeddings)
- PyMuPDF (PDF document processing)
- OpenAI API (GPT-3.5-turbo for AI responses)

**Frontend:**
- HTML5, CSS3, JavaScript
- Responsive Design
- Real-time Chat Interface

## 📁 Project Structure

```
Magsaysay_FAQchatbot/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── database.py             # Database configuration
│   ├── models.py               # SQLAlchemy ORM models
│   ├── document_processor.py   # PyMuPDF + ChromaDB integration
│   ├── rag_chatbot.py          # RAG pipeline with OpenAI
│   ├── requirements.txt        # Python dependencies
│   └── .env.example            # Environment variables template
├── frontend/
│   ├── index.html              # Main page
│   ├── styles.css              # Styling
│   └── script.js               # Frontend logic
├── documents/
│   └── pdfs/                   # Academy PDF documents (to be added)
├── chroma_data/                # ChromaDB storage (auto-created)
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Modern web browser
- OpenAI API key (get from https://platform.openai.com/api-keys)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   # Copy .env.example to .env
   cp .env.example .env
   
   # Edit .env and add your OpenAI API key
   # OPENAI_API_KEY=sk-...
   ```

5. **Initialize database:**
   ```bash
   python -c "from database import init_db; init_db()"
   ```

6. **Run the backend server:**
   ```bash
   python main.py
   # Server will run on http://localhost:8000
   ```

   FastAPI will automatically create Swagger documentation at `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Serve the frontend files:**
   - **Option A:** Using Python's built-in server:
     ```bash
     python -m http.server 3000
     ```
   
   - **Option B:** Using Node.js (if installed):
     ```bash
     npx http-server . -p 3000
     ```

   - **Option C:** Use any web server or open `index.html` directly in your browser

3. **Access the application:**
   Open http://localhost:3000 in your web browser

## 📚 Adding Academy Documents

1. **Place PDF files in `documents/pdfs/` folder:**
   ```
   documents/
   └── pdfs/
       ├── Student_Handbook.pdf
       ├── Leave_Memorandum.pdf
       ├── Academy_Rules.pdf
       └── Training_Guidelines.pdf
   ```

2. **Process documents via API:**

   You can use the document upload endpoint (to be implemented):
   ```bash
   # Example: Upload and process a document
   curl -X POST http://localhost:8000/api/documents/upload \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -F "file=@documents/pdfs/Student_Handbook.pdf" \
     -F "title=Student Handbook"
   ```

3. **Documents will be:**
   - Extracted using PyMuPDF
   - Split into chunks
   - Converted to embeddings
   - Stored in ChromaDB for efficient retrieval

## 🤖 How the Chatbot Works

### 1. **User Asks a Question:**
   ```
   "What are the requirements for leave?"
   ```

### 2. **RAG Pipeline:**
   - Question is sent to the backend
   - ChromaDB searches for relevant document chunks
   - Most relevant chunks are retrieved

### 3. **AI Generation:**
   - Retrieved context + question is sent to OpenAI
   - System prompt instructs the AI to:
     - Use academy documents as primary source
     - Avoid making up information
     - Reference document sources
     - Provide clear, concise answers

### 4. **Response Returned:**
   ```
   "According to the Leave Memorandum, requirements include:
    1. Minimum 7 days notice
    2. Approval from commanding officer
    3. Valid reason for leave
   
   Source: Leave Memorandum"
   ```

## 🔐 User Roles

### **Cadet**
- Ask questions
- View FAQs
- Submit feedback
- View conversation history

### **Administrator**
- Upload/remove documents
- Manage users
- View frequently asked questions
- Review chatbot feedback
- Monitor system usage

## 📊 Database Schema

### Users Table
```
- id (Primary Key)
- name
- email (Unique)
- password_hash
- role (cadet/admin)
- created_at
- is_active
```

### Documents Table
```
- id (Primary Key)
- title
- filename
- content (extracted text)
- file_path
- uploaded_by (Foreign Key)
- uploaded_at
- updated_at
- is_active
```

### Questions Table
```
- id (Primary Key)
- user_id (Foreign Key)
- question_text
- ai_response
- source_documents
- created_at
```

### Chat History Table
```
- id (Primary Key)
- user_id (Foreign Key)
- session_id
- role (user/assistant)
- message
- created_at
```

### Feedback Table
```
- id (Primary Key)
- user_id (Foreign Key)
- question_id (Foreign Key)
- rating (1-5)
- comment
- created_at
```

## 🔧 Configuration

Edit `backend/.env` to configure:

```env
# FastAPI
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Database
DATABASE_URL=sqlite:///./faqchatbot.db

# OpenAI API
OPENAI_API_KEY=your_api_key_here

# JWT Secret (for authentication)
JWT_SECRET_KEY=your-secret-key

# ChromaDB
CHROMA_DB_PATH=./chroma_data

# Frontend
FRONTEND_URL=http://localhost:3000
```

## 📝 API Endpoints (To Be Implemented)

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `POST /api/auth/logout` - User logout

### Chat
- `POST /api/chat/ask` - Ask a question
- `GET /api/chat/history` - Get conversation history
- `GET /api/chat/suggested-questions` - Get suggested questions

### Documents
- `POST /api/documents/upload` - Upload PDF (admin only)
- `GET /api/documents/list` - List available documents
- `GET /api/documents/{id}/download` - Download document
- `DELETE /api/documents/{id}` - Delete document (admin only)

### FAQ
- `GET /api/faq/list` - Get frequently asked questions

### Feedback
- `POST /api/feedback/submit` - Submit feedback
- `GET /api/feedback/list` - Get feedback (admin only)

## 🚨 Troubleshooting

### Issue: "OPENAI_API_KEY not set"
- Solution: Make sure you've created `.env` file and added your OpenAI API key

### Issue: ChromaDB initialization error
- Solution: Make sure `chroma_data/` directory has write permissions

### Issue: CORS errors when accessing from frontend
- Solution: The backend is configured to accept requests from localhost. Update `origins` in `main.py` if needed

### Issue: PDF extraction not working
- Solution: Make sure PDF files are in `documents/pdfs/` and are valid PDF files

## 🔄 Next Steps

1. **Implement API Routes** - Add endpoints for authentication, chat, documents, and feedback
2. **Add Admin Dashboard** - Create admin panel for document management
3. **Implement User Authentication** - Add JWT-based authentication
4. **Add Document Upload** - Implement file upload functionality
5. **Testing** - Add unit and integration tests
6. **Deployment** - Deploy to production server
7. **Analytics** - Add usage tracking and analytics

## 📦 Dependencies

See `backend/requirements.txt` for complete list:
- fastapi 🚀
- uvicorn
- pydantic
- sqlalchemy
- pymupdf (PyMuPDF)
- chromadb
- openai
- python-dotenv
- And more...

## 📄 License

This project is for Magsaysay Academy

## 🤝 Support

For issues or questions, please contact the development team.

---

**Last Updated:** August 2026  
**Status:** Initial Setup Complete ✅