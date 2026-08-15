"""
AI/RAG (Retrieval-Augmented Generation) module
Integrates with OpenAI API and ChromaDB knowledge base
"""
import os
from typing import List, Dict
from openai import OpenAI
from document_processor import DocumentProcessor


class RAGChatbot:
    """RAG-based chatbot using OpenAI and ChromaDB"""
    
    def __init__(self):
        """Initialize OpenAI client and document processor"""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set in environment variables")
        
        self.client = OpenAI(api_key=self.api_key)
        self.document_processor = DocumentProcessor()
        self.model = "gpt-3.5-turbo"
    
    def retrieve_context(self, query: str, n_results: int = 5) -> Dict:
        """
        Retrieve relevant documents from ChromaDB
        
        Args:
            query: User question
            n_results: Number of chunks to retrieve
            
        Returns:
            Dictionary with retrieved context
        """
        results = self.document_processor.search_knowledge_base(query, n_results)
        
        context_text = "\n".join([
            f"Source: {result['metadata'].get('title', 'Unknown')}\n{result['content']}"
            for result in results
        ])
        
        return {
            "query": query,
            "context": context_text,
            "sources": [result['metadata'] for result in results],
            "num_results": len(results)
        }
    
    def generate_response(self, query: str, context: str) -> Dict:
        """
        Generate response using OpenAI with retrieved context (RAG approach)
        
        Args:
            query: User question
            context: Retrieved context from knowledge base
            
        Returns:
            Dictionary with generated response
        """
        try:
            system_prompt = """You are a helpful AI assistant for Magsaysay Academy. 
Your role is to answer questions about academy rules, procedures, handbooks, memoranda, and schedules.

Important guidelines:
1. Always use the provided academy documents as your primary source of information
2. If the information is not in the provided documents, say "I don't have that information in the academy documents"
3. Be clear and concise in your answers
4. When possible, reference which document your answer comes from
5. Do not make up information or provide guidance based on general knowledge if it contradicts academy documents
6. If a question seems outside the scope of academy documents, politely redirect to appropriate resources"""
            
            user_prompt = f"""Based on the following academy documents, please answer this question:

Question: {query}

Academy Documents:
{context}

Please provide a helpful and accurate answer based on the documents provided."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return {
                "success": True,
                "response": response.choices[0].message.content,
                "tokens_used": response.usage.total_tokens
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def answer_question(self, question: str) -> Dict:
        """
        End-to-end RAG pipeline: retrieve context and generate response
        
        Args:
            question: User question
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
        try:
            # Retrieve context from knowledge base
            retrieval_result = self.retrieve_context(question)
            
            if not retrieval_result["context"]:
                return {
                    "success": False,
                    "error": "No relevant documents found in knowledge base",
                    "question": question
                }
            
            # Generate response using context
            response_result = self.generate_response(question, retrieval_result["context"])
            
            if not response_result["success"]:
                return response_result
            
            return {
                "success": True,
                "question": question,
                "answer": response_result["response"],
                "sources": retrieval_result["sources"],
                "tokens_used": response_result["tokens_used"]
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "question": question
            }
