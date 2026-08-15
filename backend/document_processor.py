"""
Document processing module using PyMuPDF for PDF extraction
and ChromaDB for embeddings and storage
"""
import fitz  # PyMuPDF
import chromadb
from chromadb.config import Settings
import os
import re
from typing import List, Dict


class DocumentProcessor:
    """Process PDF documents and store embeddings in ChromaDB"""
    
    def __init__(self, chroma_db_path: str = None):
        """Initialize ChromaDB client"""
        self.chroma_db_path = chroma_db_path or os.getenv("CHROMA_DB_PATH", "./chroma_data")
        chroma_db_path = self.chroma_db_path
        
        # Create ChromaDB directory if it doesn't exist
        if not os.path.exists(chroma_db_path):
            os.makedirs(chroma_db_path)
        
        # Initialize ChromaDB
        settings = Settings(
            chroma_db_impl="duckdb",
            persist_directory=chroma_db_path,
            anonymized_telemetry=False
        )
        self.client = chromadb.Client(settings)
        self.collection = self.client.get_or_create_collection(
            name="academy_documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using PyMuPDF"""
        try:
            text = ""
            pdf_document = fitz.open(pdf_path)
            
            for page_number in range(len(pdf_document)):
                page = pdf_document[page_number]
                text += f"\n--- Page {page_number + 1} ---\n"
                text += page.get_text()
            
            pdf_document.close()
            return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    def split_text_into_chunks(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into smaller chunks for better embedding"""
        chunks = []
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        current_chunk = ""
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= chunk_size:
                current_chunk += " " + sentence
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
        
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def process_document(self, pdf_path: str, document_id: str, title: str) -> Dict:
        """
        Process a PDF document and store in ChromaDB
        
        Args:
            pdf_path: Path to the PDF file
            document_id: Unique identifier for the document
            title: Title of the document
            
        Returns:
            Dictionary with processing results
        """
        try:
            # Extract text from PDF
            text = self.extract_text_from_pdf(pdf_path)
            
            if not text:
                return {"success": False, "error": "No text extracted from PDF"}
            
            # Split into chunks
            chunks = self.split_text_into_chunks(text)
            
            # Add to ChromaDB collection
            metadatas = [
                {
                    "document_id": document_id,
                    "title": title,
                    "chunk_index": i
                }
                for i in range(len(chunks))
            ]
            
            self.collection.add(
                ids=[f"{document_id}_chunk_{i}" for i in range(len(chunks))],
                documents=chunks,
                metadatas=metadatas
            )
            
            return {
                "success": True,
                "document_id": document_id,
                "title": title,
                "chunks_created": len(chunks),
                "text_length": len(text)
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def search_knowledge_base(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search the knowledge base for relevant documents
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of relevant document chunks with metadata
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            formatted_results = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        "content": doc,
                        "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                        "distance": results['distances'][0][i] if results['distances'] else 0
                    })
            
            return formatted_results
        
        except Exception as e:
            print(f"Error searching knowledge base: {e}")
            return []
    
    def remove_document(self, document_id: str) -> Dict:
        """Remove a document and its chunks from ChromaDB"""
        try:
            # Get all chunks for this document
            results = self.collection.get(
                where={"document_id": {"$eq": document_id}}
            )
            
            if results and results['ids']:
                self.collection.delete(ids=results['ids'])
                return {
                    "success": True,
                    "document_id": document_id,
                    "chunks_deleted": len(results['ids'])
                }
            
            return {"success": False, "error": "Document not found"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
