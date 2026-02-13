"""
LangChain Integration for Healthcare RAG Chatbot
Manages LLM calls, tool execution, and response generation.
"""

import re
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from config.settings import OPENAI_API_KEY, MODEL_NAME, TEMPERATURE, MAX_TOKENS
from src.utils.logger import logger
from src.rag.retriever import HealthcareRetriever
from src.prompts.templates import template_manager
from src.tools.symptom_checker import symptom_checker
from src.tools.medication_info import medication_info
from src.tools.bmi_calculator import bmi_calculator
from src.tools.appointment_scheduler import appointment_scheduler
from src.utils.cache_manager import cache_manager


class HealthcareLLMChain:
    """Manages LLM interactions with RAG and tool calling."""
    
    def __init__(self):
        """Initialize the LLM chain."""
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
            openai_api_key=OPENAI_API_KEY
        )
        
        self.retriever = HealthcareRetriever()
        
        logger.info("LLM Chain initialized successfully")
    
    def _parse_bmi_input(self, input_str: str) -> str:
        """Parse BMI input from natural language."""
        numbers = re.findall(r'\d+\.?\d*', input_str)
        if len(numbers) >= 2:
            weight = float(numbers[0])
            height = float(numbers[1])
            return bmi_calculator.run(weight_kg=weight, height_cm=height)
        return "Please provide both weight (kg) and height (cm)."
    
    def _should_use_tool(self, query: str) -> tuple:
        """
        Determine if a tool should be used based on the query.
        
        Returns:
            (should_use, tool_name, extracted_input)
        """
        query_lower = query.lower()
        
        # Check for symptom checker
        symptom_keywords = ["symptom", "feel", "pain", "fever", "cough", "headache", "nausea", 
                           "tired", "sick", "hurt", "ache", "sore", "what could it be", "experiencing"]
        if any(keyword in query_lower for keyword in symptom_keywords):
            if any(word in query_lower for word in ["i have", "i'm experiencing", "experiencing", 
                                                      "suffering from", "i feel", "feeling"]):
                return True, "symptom_checker", query
        
        # Check for medication info
        med_keywords = ["medication", "medicine", "drug", "pill", "prescription", "ibuprofen", 
                       "aspirin", "acetaminophen", "tylenol", "advil", "metformin", "lisinopril",
                       "side effect", "dosage", "tell me about"]
        if any(keyword in query_lower for keyword in med_keywords):
            common_meds = ["ibuprofen", "aspirin", "acetaminophen", "metformin", "lisinopril", 
                          "tylenol", "advil", "panadol", "motrin", "albuterol"]
            for med in common_meds:
                if med in query_lower:
                    return True, "medication_info", med
            if "about" in query_lower:
                words = query_lower.split()
                for i, word in enumerate(words):
                    if word == "about" and i + 1 < len(words):
                        potential_med = words[i + 1].strip("?.,!")
                        return True, "medication_info", potential_med
        
        # Check for BMI calculator
        bmi_keywords = ["bmi", "body mass index", "calculate"]
        has_numbers = bool(re.search(r'\d+', query))
        if (any(keyword in query_lower for keyword in bmi_keywords) and has_numbers):
            return True, "bmi_calculator", query
        
        if "weigh" in query_lower and ("cm" in query_lower or "kg" in query_lower):
            return True, "bmi_calculator", query
        
        # Check for appointment scheduler
        appt_keywords = ["appointment", "schedule", "book", "visit", "checkup", "check-up", 
                        "see a doctor", "doctor visit", "dental", "physical exam"]
        if any(keyword in query_lower for keyword in appt_keywords):
            if "dental" in query_lower:
                return True, "appointment_scheduler", "dental"
            elif "checkup" in query_lower or "check-up" in query_lower:
                return True, "appointment_scheduler", "general checkup"
            elif "physical" in query_lower:
                return True, "appointment_scheduler", "physical therapy"
            else:
                return True, "appointment_scheduler", "general checkup"
        
        return False, "", ""
    
    def get_response(self, query: str, chat_history: List = None) -> Dict[str, Any]:
        """
        Get response for user query with RAG and tools.
        
        Args:
            query: User's question
            chat_history: Previous conversation history
            
        Returns:
            Dictionary with response and metadata
        """
        logger.info(f"Processing query: {query[:100]}...")
        
        try:
            # Check if we should use a tool
            should_use, tool_name, tool_input = self._should_use_tool(query)
            
            if should_use:
                logger.info(f"Using tool: {tool_name} with input: {tool_input[:50]}...")
                
                tool_response = None
                
                if tool_name == "symptom_checker":
                    tool_response = symptom_checker.run(symptoms=tool_input)
                elif tool_name == "medication_info":
                    tool_response = medication_info.run(medication_name=tool_input)
                elif tool_name == "bmi_calculator":
                    tool_response = self._parse_bmi_input(tool_input)
                elif tool_name == "appointment_scheduler":
                    tool_response = appointment_scheduler.run(appointment_type=tool_input)
                
                if tool_response:
                    logger.info(f"Tool {tool_name} executed successfully")
                    return {
                        "response": tool_response,
                        "sources": [],
                        "success": True,
                        "tool_used": tool_name,
                        "cached": False
                    }
            
            # If no tool or tool failed, use RAG
            logger.info("Using RAG for response")
            docs = self.retriever.retrieve(query)
            
            # Format context
            if docs:
                context = "\n\n".join([
                    f"Source: {doc.metadata.get('source', 'Unknown')}\nContent: {doc.page_content[:1000]}"
                    for doc in docs[:3]
                ])
            else:
                context = "No specific medical documentation found for this query."
            
            # CHECK CACHE FIRST
            cached_response = cache_manager.get_cached_response(
                query=query,
                model=self.llm.model_name,
                context=context
            )
            
            if cached_response:
                logger.info("✅ Response retrieved from cache")
                return {
                    "response": cached_response,
                    "sources": self.retriever.format_docs(docs) if docs else [],
                    "success": True,
                    "cached": True
                }
            
            # CACHE MISS - Generate response
            logger.info("⚠️ Cache miss - calling LLM")
            
            system_prompt = template_manager.get_system_prompt()
            
            messages = [
                SystemMessage(content=system_prompt),
            ]
            
            if chat_history:
                for msg in chat_history[-6:]:
                    if msg["role"] == "user":
                        messages.append(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "assistant":
                        messages.append(AIMessage(content=msg["content"]))
            
            if context != "No specific medical documentation found for this query.":
                user_message = f"""Based on the following medical information, please answer the user's question.

Medical Context:
{context}

User Question: {query}

Please provide a helpful, accurate response based on the context above. Include relevant details and always remind users to consult healthcare professionals for medical decisions."""
            else:
                user_message = f"""{query}

Please provide a helpful response based on your medical knowledge. Always include appropriate disclaimers and remind users to consult healthcare professionals."""

            messages.append(HumanMessage(content=user_message))
            
            response = self.llm.invoke(messages)
            
            # CACHE THE RESPONSE
            cache_manager.cache_response(
                query=query,
                response=response.content,
                model=self.llm.model_name,
                context=context,
                cost=0.01,
                sources=self.retriever.format_docs(docs) if docs else []
            )
            
            logger.info("RAG response generated and cached")
            
            return {
                "response": response.content,
                "sources": self.retriever.format_docs(docs) if docs else [],
                "success": True,
                "cached": False
            }
            
        except Exception as e:
            logger.error(f"Error getting response: {str(e)}", exc_info=True)
            
            fallback = """I apologize, but I encountered an error processing your request. 

Please try:
- Rephrasing your question
- Being more specific about what you'd like to know
- Asking about a different topic

If you're experiencing a medical emergency, please call emergency services or visit the nearest hospital immediately."""
            
            return {
                "response": fallback,
                "sources": [],
                "success": False,
                "error": str(e),
                "cached": False
            }
    
    def simple_response(self, query: str) -> str:
        """Get simple response without RAG (for testing)."""
        try:
            messages = [
                SystemMessage(content=template_manager.get_system_prompt()),
                HumanMessage(content=query)
            ]
            
            response = self.llm.invoke(messages)
            return response.content
            
        except Exception as e:
            logger.error(f"Error in simple response: {str(e)}")
            return "Error generating response."