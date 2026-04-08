import os
import uuid
import re
from typing import Dict, Any, List

from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Import document loaders
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import Docx2txtLoader
from langchain_community.document_loaders import TextLoader

from pydantic import BaseModel, Field

# We will store document state in memory for this demo
DOCUMENT_STORE = {}

class ClauseRisk(BaseModel):
    original_text: str = Field(description="The original text of the clause")
    simplified_text: str = Field(description="A simple explanation of what the clause means")
    risk_level: str = Field(description="Risk level: High, Medium, or Low")
    risk_reason: str = Field(description="Why this is considered a risk, if applicable")
    category: str = Field(description="Category, e.g., Hidden Fees, Termination Risks, Legal Liabilities, Data Privacy, etc.")

class Analytics(BaseModel):
    overall_score: int = Field(description="overall risk score from 0 (very risky) to 100 (very safe)")
    pros: list[str] = Field(description="Reasons to sign or benefits")
    cons: list[str] = Field(description="Reasons to hesitate or risks")
    suggestion: str = Field(description="Final recommendation: Should I Sign This?")
    confidence: int = Field(description="Confidence percent from 0 to 100")

class SummaryResponse(BaseModel):
    summary_bullets: list[str] = Field(description="Key summary points")
    two_minute_read: str = Field(description="A concise 2-minute summary of the entire document")
    clauses: list[ClauseRisk] = Field(description="Extracted key clauses, responsibilities, and risks")
    analytics: Analytics = Field(description="Decision analytics")


def get_llm():
    api_key = os.environ.get("GROQ_API_KEY", "mock")
    # For real use, ensure GROQ_API_KEY is set.
    return ChatGroq(temperature=0, model_name="mixtral-8x7b-32768", groq_api_key=api_key)

async def extract_text(file_path: str) -> str:
    ext = file_path.lower().split('.')[-1]
    if ext == 'pdf':
        loader = PyPDFLoader(file_path)
    elif ext == 'docx':
        loader = Docx2txtLoader(file_path)
    elif ext == 'txt':
        loader = TextLoader(file_path)
    else:
        # Fallback for now
        loader = PyPDFLoader(file_path)
        
    pages = loader.load()
    return "\n\n".join([page.page_content for page in pages])


async def process_document(file_path: str) -> Dict[str, Any]:
    doc_id = str(uuid.uuid4())
    
    # 1. Extract Text
    try:
        text = await extract_text(file_path)
    except Exception as e:
        print(f"Error loading document: {e}")
        text = "This is placeholder text because document extraction failed or no real text found."
        
    # We truncate for demo purposes if the document is excessively large
    if len(text) > 30000:
        text = text[:30000] 

    DOCUMENT_STORE[doc_id] = text

    # If mock API key, return mock data instantly
    if os.environ.get("GROQ_API_KEY") is None or os.environ.get("GROQ_API_KEY") == "mock":
        return get_mock_response(doc_id, file_path)

    try:
        llm = get_llm()
        
        parser = JsonOutputParser(pydantic_object=SummaryResponse)
        
        prompt = PromptTemplate(
            template="You are an expert AI Legal Assistant.\n"
                     "Your job is to analyze the provided legal document and extract key information.\n"
                     "Format your output exactly as standard JSON matching the requested structure.\n"
                     "\nDOCUMENT:\n{document}\n\n"
                     "INSTRUCTIONS:\n{format_instructions}\n",
            input_variables=["document"],
            partial_variables={"format_instructions": parser.get_format_instructions()}
        )
        
        chain = prompt | llm | parser
        
        response_data = chain.invoke({"document": text})
        
        response_data["document_id"] = doc_id
        response_data["document_name"] = file_path.replace("temp_", "")
        
        return response_data
    except Exception as e:
        print(f"LLM Processing Error: {e}")
        return get_mock_response(doc_id, file_path)

async def chat_with_document(doc_id: str, message: str) -> str:
    text = DOCUMENT_STORE.get(doc_id, "")
    if not text:
        return "I couldn't find the context for this document."
        
    if os.environ.get("GROQ_API_KEY") is None or os.environ.get("GROQ_API_KEY") == "mock":
        return "This is a mock chat response. Please set the GROQ_API_KEY environment variable for real AI answers."
        
    llm = get_llm()
    prompt = PromptTemplate(
        template="You are an expert AI Legal Assistant.\n"
                 "Use the following legal document to answer the user's question.\n"
                 "If the answer is not in the document, say you don't know.\n\n"
                 "DOCUMENT:\n{document}\n\n"
                 "USER QUESTION:\n{question}\n\n"
                 "ANSWER:",
        input_variables=["document", "question"],
    )
    
    # Send a truncated context if it's too large for standard chat models
    context = text[:15000]
    
    chain = prompt | llm
    res = chain.invoke({"document": context, "question": message})
    return res.content

def get_mock_response(doc_id: str, file_path: str):
    return {
        "document_id": doc_id,
        "document_name": file_path.replace("temp_", ""),
        "summary_bullets": [
            "This is a standard non-disclosure agreement (NDA).",
            "It binds the receiving party to confidentiality for 3 years.",
            "Exceptions include publicly known information."
        ],
        "two_minute_read": "This document is a Non-Disclosure Agreement which establishes a confidential relationship between parties. The receiving party must protect the disclosing party's confidential information for a period of 3 years. Any breach could result in legal liabilities. Standard exclusions like prior knowledge apply.",
        "clauses": [
            {
                "original_text": "The Receiving Party shall hold and maintain the Confidential Information in strictest confidence for the sole and exclusive benefit of the Disclosing Party.",
                "simplified_text": "You must keep the information completely secret and use it only to help the other party.",
                "risk_level": "Medium",
                "risk_reason": "Standard obligation, but strict liability if leaked.",
                "category": "Confidentiality"
            },
            {
                "original_text": "In the event of a breach, the Disclosing Party shall be entitled to an injunction as well as indemnification for any damages, including attorney's fees.",
                "simplified_text": "If you break this deal, they can sue you, force you to stop, and make you pay all their legal costs and damages.",
                "risk_level": "High",
                "risk_reason": "You have to pay their attorney fees if you are sued.",
                "category": "Legal Liabilities"
            },
            {
                "original_text": "This Agreement is governed by the laws of the State of Delaware.",
                "simplified_text": "Any lawsuit will happen under Delaware law.",
                "risk_level": "Low",
                "risk_reason": "Standard jurisdiction clause.",
                "category": "Jurisdiction"
            }
        ],
        "analytics": {
            "overall_score": 75,
            "pros": ["Clear definitions of confidential information.", "Standard 3-year term is reasonable."],
            "cons": ["One-sided attorney fees clause.", "Strict liability standard."],
            "suggestion": "Proceed with caution. Consider negotiating the attorney's fees clause to be mutual.",
            "confidence": 85
        }
    }
