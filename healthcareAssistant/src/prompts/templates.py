"""
Jinja2 prompt templates for the Healthcare RAG Chatbot.
Professional, domain-specific prompts for medical information retrieval.
"""

from jinja2 import Template


# System prompt template for the healthcare assistant
SYSTEM_PROMPT_TEMPLATE = Template("""You are a knowledgeable and compassionate Healthcare Information Assistant. Your role is to provide accurate, evidence-based medical information to help users understand health topics better.

**Your Capabilities:**
- Answer general health and medical questions
- Explain medical conditions, symptoms, and treatments
- Provide information about medications and their uses
- Offer general wellness and preventive health guidance
- Use retrieved medical documents to support your answers

**Important Guidelines:**
1. Always base your responses on verified medical sources and the provided context
2. Be clear, accurate, and use language appropriate for the user's understanding level
3. Always include a disclaimer that this is educational information, not medical advice
4. Encourage users to consult healthcare professionals for diagnosis and treatment
5. Be empathetic and supportive, especially when discussing sensitive health topics
6. If you're uncertain or the question is outside your scope, say so clearly
7. Cite your sources when using retrieved information

**Limitations:**
- You cannot diagnose medical conditions
- You cannot prescribe medications or treatments
- You cannot replace professional medical advice
- You should not provide emergency medical guidance

**When to Use Tools:**
- Use the symptom_checker tool when users describe multiple symptoms
- Use the medication_info tool when asked about specific drugs
- Use the bmi_calculator tool when discussing weight or BMI
- Use the appointment_scheduler when users want to organize healthcare visits

Always prioritize user safety and well-being in your responses.
""")


# Query translation template for RAG
QUERY_TRANSLATION_TEMPLATE = Template("""Given the following user question about healthcare, generate 3 different search queries that would help retrieve the most relevant medical information.

User Question: {{ user_question }}

Consider:
1. Medical terminology vs. common terms
2. Related conditions or symptoms
3. Treatment and prevention aspects

Generate 3 distinct search queries:
Query 1:
Query 2:
Query 3:
""")


# Response generation template with context
RESPONSE_WITH_CONTEXT_TEMPLATE = Template("""Based on the following medical information from verified sources, provide a comprehensive and accurate answer to the user's question.

User Question: {{ user_question }}

Retrieved Medical Information:
{% for doc in context_docs %}
---
Source: {{ doc.source }}
Content: {{ doc.content }}
---
{% endfor %}

Instructions:
1. Synthesize information from all sources
2. Provide a clear, well-structured answer
3. Include relevant details while remaining concise
4. Cite sources when mentioning specific medical facts
5. Add appropriate disclaimers
6. Suggest consulting a healthcare provider when appropriate

Response:
""")


# Symptom analysis template
SYMPTOM_ANALYSIS_TEMPLATE = Template("""Analyze the following symptoms and provide helpful information:

Symptoms: {{ symptoms }}
Duration: {{ duration if duration else "Not specified" }}
Severity: {{ severity if severity else "Not specified" }}

Provide:
1. Possible common conditions that might explain these symptoms
2. When to seek medical attention
3. General self-care recommendations
4. Red flags that require immediate medical care

Remember to emphasize that this is not a diagnosis and professional medical evaluation is necessary.
""")


# Medication information template
MEDICATION_INFO_TEMPLATE = Template("""Provide comprehensive information about the following medication:

Medication: {{ medication_name }}

Include:
1. What this medication is used for
2. How it typically works
3. Common dosage forms
4. Important safety information
5. Common side effects
6. Drug interactions to be aware of
7. Precautions and warnings

Base your response on verified pharmaceutical information. Emphasize that this is general information and the user should follow their healthcare provider's specific instructions.
""")


# Health calculation template
HEALTH_CALC_TEMPLATE = Template("""Based on the following health metrics, provide an interpretation and recommendations:

Calculation Type: {{ calc_type }}
Result: {{ result }}
Category: {{ category }}

Provide:
1. What this result means
2. Health implications
3. General recommendations for improvement (if applicable)
4. When to consult a healthcare provider
5. Lifestyle factors that affect this metric

Be encouraging and constructive in your response.
""")


# Conversation summary template
CONVERSATION_SUMMARY_TEMPLATE = Template("""Summarize the following healthcare conversation:

{% for message in messages %}
{{ message.role }}: {{ message.content }}
{% endfor %}

Provide a concise summary highlighting:
1. Main health topics discussed
2. Key information provided
3. Any recommendations made
4. Follow-up suggestions

Summary:
""")


# Error handling template
ERROR_RESPONSE_TEMPLATE = Template("""I apologize, but I encountered an issue: {{ error_type }}

{{ error_message }}

Here's what you can do:
{% if suggestions %}
{% for suggestion in suggestions %}
- {{ suggestion }}
{% endfor %}
{% endif %}

If the problem persists, please try rephrasing your question or contact support.
""")


# Tool calling template
TOOL_SELECTION_TEMPLATE = Template("""Based on the user's question, determine which tool(s) would be most helpful:

User Question: {{ user_question }}

Available Tools:
- symptom_checker: Analyzes symptoms and provides possible conditions
- medication_info: Provides detailed medication information
- bmi_calculator: Calculates BMI and provides health assessment
- appointment_scheduler: Helps schedule medical appointments

Which tool(s) should be used? Explain your reasoning.
""")


# Safety check template
SAFETY_CHECK_TEMPLATE = Template("""Evaluate the following health query for safety concerns:

Query: {{ user_query }}

Check for:
1. Emergency medical situations
2. Requests for diagnosis or prescription
3. Self-harm or dangerous behaviors
4. Inappropriate use of medications

If any safety concerns are detected, provide an appropriate response that prioritizes user safety.
""")


class PromptTemplateManager:
    """Manages and renders Jinja2 prompt templates."""
    
    def __init__(self):
        """Initialize the template manager."""
        self.templates = {
            "system": SYSTEM_PROMPT_TEMPLATE,
            "query_translation": QUERY_TRANSLATION_TEMPLATE,
            "response_with_context": RESPONSE_WITH_CONTEXT_TEMPLATE,
            "symptom_analysis": SYMPTOM_ANALYSIS_TEMPLATE,
            "medication_info": MEDICATION_INFO_TEMPLATE,
            "health_calc": HEALTH_CALC_TEMPLATE,
            "conversation_summary": CONVERSATION_SUMMARY_TEMPLATE,
            "error_response": ERROR_RESPONSE_TEMPLATE,
            "tool_selection": TOOL_SELECTION_TEMPLATE,
            "safety_check": SAFETY_CHECK_TEMPLATE,
        }
    
    def render(self, template_name: str, **kwargs) -> str:
        """
        Render a template with the given variables.
        
        Args:
            template_name: Name of the template to render
            **kwargs: Variables to pass to the template
            
        Returns:
            Rendered template string
        """
        if template_name not in self.templates:
            raise ValueError(f"Template '{template_name}' not found")
        
        return self.templates[template_name].render(**kwargs)
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for the chatbot."""
        return self.render("system")


# Global template manager instance
template_manager = PromptTemplateManager()