# Quick Start Guide - Magsaysay Academy FAQ Chatbot

This guide will help you get the project running in just a few minutes.

## ⚡ Quick Setup (5 minutes)

### 1. Backend Setup

```bash
# Navigate to backend folder
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with your OpenAI API key
# Copy .env.example to .env and edit
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=your_api_key_here

# Initialize database
python -c "from database import init_db; init_db()"

# Start the server
python main.py
# ✅ Backend running on http://localhost:8000
```

### 2. Frontend Setup (in a new terminal)

```bash
# Navigate to frontend folder
cd frontend

# Start a simple HTTP server
python -m http.server 3000
# ✅ Frontend running on http://localhost:3000
```

### 3. Open in Browser

Go to http://localhost:3000

**That's it! 🎉**

---

## 🧪 Testing the Chatbot

1. Log in (create test account or use any credentials)
2. Type a question: "What are academy rules?"
3. The chatbot will search ChromaDB and respond using the RAG pipeline

## 📚 Adding Your First Document

1. Place a PDF in `documents/pdfs/` folder
2. In a Python terminal:
   ```python
   from backend.document_processor import DocumentProcessor
   
   processor = DocumentProcessor()
   result = processor.process_document(
       pdf_path="documents/pdfs/your_document.pdf",
       document_id="doc_001",
       title="Document Title"
   )
   print(result)
   ```

## 🔑 Environment Variables

Create `backend/.env`:
```
OPENAI_API_KEY=your_key_here
DATABASE_URL=sqlite:///./faqchatbot.db
JWT_SECRET_KEY=your-secret-key
```

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| Module not found | Run `pip install -r requirements.txt` in virtual environment |
| OPENAI_API_KEY not set | Add key to `.env` file |
| Port already in use | Change port in `main.py` or `http.server` command |
| CORS errors | Make sure frontend URL is in `origins` in `main.py` |

## 📝 Project Files Overview

```
backend/
├── main.py                  → FastAPI app entry point
├── database.py              → Database config
├── models.py                → Database models (Users, Documents, Questions, etc.)
├── document_processor.py    → PyMuPDF + ChromaDB integration
├── rag_chatbot.py          → AI response generation
└── requirements.txt         → Python packages

frontend/
├── index.html              → Main UI page
├── styles.css              → Styling
└── script.js               → Chat logic & API calls
```

## 🚀 What's Next?

After getting it running, you can:

1. **Add More Documents** → Put PDFs in `documents/pdfs/`
2. **Customize UI** → Edit `frontend/styles.css`
3. **Add API Routes** → Create endpoints in `backend/main.py`
4. **Implement Admin Panel** → Add admin routes for document management
5. **Deploy** → Use Docker/Heroku/AWS for production

## 📞 Need Help?

- Check README.md for full documentation
- Review error messages in terminal
- Verify all dependencies are installed
- Make sure OpenAI API key is valid

---

**Happy coding! 🚀**
