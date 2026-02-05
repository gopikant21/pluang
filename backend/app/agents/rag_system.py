"""
RAG (Retrieval-Augmented Generation) functionality for HR information queries.
Handles document retrieval and context-aware response generation.
"""

from typing import List, Dict, Any, Optional
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain.schema import Document
import os
import json
from pathlib import Path

from app.core.config import settings
from app.utils.helpers import logger

class HRDocumentRAG:
    """
    RAG system for HR documents and policies.
    Retrieves relevant context and generates informed responses.
    """
    
    def __init__(self):
        """Initialize RAG components"""
        try:
            # Initialize LLM for response generation
            self.llm = ChatGoogleGenerativeAI(
                model="gemma-3-12b",
                google_api_key=settings.google_api_key,
                temperature=0.3,  # Slightly higher for more natural responses
                max_output_tokens=500,
            )
            
            # Initialize embeddings (using Google Gemini embeddings)
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=settings.google_api_key
            )
            
            # Text splitter for document chunks
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len,
            )
            
            # Vector store (will be loaded/created)
            self.vector_store: Optional[FAISS] = None
            
            # Load HR documents
            self._load_hr_documents()
            
        except Exception as e:
            logger.error(f"Failed to initialize RAG system: {e}")
            # Fallback to basic responses without RAG
            self.vector_store = None
    
    def _load_hr_documents(self):
        """Load and process HR documents into vector store"""
        try:
            # Define HR document content (in production, load from files)
            hr_documents = self._get_sample_hr_documents()
            
            # Create document objects
            documents = []
            for doc_name, content in hr_documents.items():
                doc = Document(
                    page_content=content,
                    metadata={"source": doc_name, "type": "hr_policy"}
                )
                documents.append(doc)
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            # Create vector store
            if chunks and hasattr(self, 'embeddings'):
                self.vector_store = FAISS.from_documents(chunks, self.embeddings)
                logger.info(f"Loaded {len(chunks)} document chunks into vector store")
            else:
                logger.warning("No embeddings available, RAG functionality disabled")
                
        except Exception as e:
            logger.error(f"Failed to load HR documents: {e}")
            self.vector_store = None
    
    def _get_sample_hr_documents(self) -> Dict[str, str]:
        """Sample HR documents (in production, load from actual files)"""
        return {
            "leave_policy": """
            LEAVE POLICY
            
            Types of Leave:
            1. Casual Leave: 12 days per year
               - Can be taken for personal reasons
               - Advance approval required for more than 2 consecutive days
               - Cannot be carried forward to next year
            
            2. Sick Leave: 10 days per year
               - For medical emergencies and illness
               - Medical certificate required for more than 3 consecutive days
               - Unused sick leave can be carried forward (max 30 days)
            
            3. Vacation Leave: 15 days per year
               - For planned holidays and vacations
               - Must be applied 15 days in advance
               - Subject to manager approval and team schedule
            
            4. Maternity Leave: 180 days
               - Available to female employees
               - Can be taken before and after delivery
               - Full salary during leave period
            
            5. Paternity Leave: 15 days
               - Available to male employees for newborn care
               - Must be taken within 6 months of birth
            
            Leave Application Process:
            1. Submit application through HR portal
            2. Manager approval required
            3. HR team notification
            4. Leave balance updated automatically
            """,
            
            "benefits_policy": """
            EMPLOYEE BENEFITS
            
            Health Benefits:
            - Medical insurance coverage for employee and family
            - Annual health checkup reimbursement up to $500
            - Dental and vision coverage included
            - Mental health counseling support
            
            Financial Benefits:
            - Provident fund with company matching (12% of basic salary)
            - Performance bonus (10-30% of annual salary)
            - Stock options for senior employees
            - Professional development allowance: $2000/year
            
            Work-Life Balance:
            - Flexible working hours (core hours: 10 AM - 4 PM)
            - Work from home up to 3 days per week
            - Wellness programs and gym membership
            - Employee assistance programs
            
            Time Off:
            - Annual leave as per leave policy
            - Public holidays as per company calendar
            - Additional floating holidays (2 days)
            - Sabbatical leave for long-term employees (5+ years)
            """,
            
            "company_policies": """
            COMPANY POLICIES AND PROCEDURES
            
            Code of Conduct:
            - Professional behavior expected at all times
            - Zero tolerance for harassment or discrimination
            - Confidentiality of company information mandatory
            - Conflict of interest must be disclosed
            
            Working Hours:
            - Standard work week: Monday to Friday
            - Core working hours: 10:00 AM to 4:00 PM
            - Flexible start time between 8:00 AM to 10:00 AM
            - Total working hours: 40 hours per week
            
            Remote Work Policy:
            - Eligible after 6 months of employment
            - Maximum 3 days per week from home
            - Prior approval from manager required
            - Must maintain productivity standards
            
            Performance Management:
            - Annual performance reviews in January
            - Mid-year check-ins in July
            - Goal setting and tracking quarterly
            - 360-degree feedback process
            
            Expense Policy:
            - Business expenses must be pre-approved
            - Receipts required for all claims
            - Reimbursement within 30 days
            - Monthly expense limit: $1000 per employee
            """
        }
    
    def retrieve_context(self, query: str, top_k: int = 3) -> List[str]:
        """Retrieve relevant document chunks for the query"""
        if not self.vector_store:
            logger.warning("Vector store not available, returning empty context")
            return []
        
        try:
            # Perform similarity search
            relevant_docs = self.vector_store.similarity_search(query, k=top_k)
            
            # Extract content from documents
            context_chunks = []
            for doc in relevant_docs:
                context_chunks.append(doc.page_content)
            
            logger.info(f"Retrieved {len(context_chunks)} relevant chunks for query")
            return context_chunks
            
        except Exception as e:
            logger.error(f"Context retrieval failed: {e}")
            return []
    
    def generate_response(self, query: str, context: List[str]) -> str:
        """Generate response using retrieved context"""
        try:
            if not context:
                return "Sorry, I could not find this information in the available HR documents."
            
            # Combine context chunks
            combined_context = "\n\n".join(context)
            
            # Create prompt for response generation
            prompt = f"""You are an HR assistant. Answer the user's question using ONLY the provided context from HR documents.

CONTEXT:
{combined_context}

USER QUESTION: {query}

INSTRUCTIONS:
- Answer strictly using the retrieved context
- Be helpful, professional, and concise
- If the answer is not in the context, say "Sorry, I could not find this information in the available HR documents."
- Do not make up or hallucinate any information
- Format your response clearly

RESPONSE:"""
            
            # Generate response using LLM
            response = self.llm.invoke(prompt)
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return "Sorry, I encountered an error while processing your request. Please try again."
    
    def answer_query(self, query: str) -> str:
        """Complete RAG pipeline: retrieve context and generate answer"""
        try:
            # Retrieve relevant context
            context = self.retrieve_context(query)
            
            # Generate response using context
            response = self.generate_response(query, context)
            
            logger.info(f"Generated RAG response for query: {query[:50]}...")
            return response
            
        except Exception as e:
            logger.error(f"RAG pipeline failed: {e}")
            return "Sorry, I could not find this information in the available HR documents."