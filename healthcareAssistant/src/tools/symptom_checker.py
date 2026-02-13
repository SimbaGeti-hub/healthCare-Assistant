"""
Symptom Checker Tool
Analyzes user-reported symptoms and provides preliminary health guidance.
"""

from typing import List, Dict


class SymptomChecker:
    """Checks symptoms and provides health recommendations."""
    
    def __init__(self):
        """Initialize symptom checker with knowledge base."""
        self.symptom_patterns = self._load_symptom_patterns()
        self.last_analysis = {}  # For visualization
    
    def _load_symptom_patterns(self) -> Dict:
        """Load symptom pattern database."""
        return {
            "respiratory": {
                "keywords": ["cough", "breathing", "shortness of breath", "wheezing", 
                            "congestion", "runny nose", "sore throat", "chest tightness"],
                "possible_conditions": [
                    "Common Cold",
                    "Influenza (Flu)",
                    "COVID-19",
                    "Asthma",
                    "Bronchitis",
                    "Pneumonia"
                ],
                "urgency": "moderate",
                "red_flags": ["severe difficulty breathing", "chest pain", "blue lips"]
            },
            "fever": {
                "keywords": ["fever", "temperature", "chills", "sweating", "hot", "burning up"],
                "possible_conditions": [
                    "Viral Infection",
                    "Bacterial Infection",
                    "Influenza",
                    "COVID-19",
                    "Urinary Tract Infection"
                ],
                "urgency": "moderate",
                "red_flags": ["fever above 103°F (39.4°C)", "fever lasting more than 3 days", 
                            "seizures", "severe headache"]
            },
            "digestive": {
                "keywords": ["nausea", "vomiting", "diarrhea", "stomach pain", "abdominal pain",
                           "constipation", "bloating", "cramps"],
                "possible_conditions": [
                    "Gastroenteritis (Stomach Flu)",
                    "Food Poisoning",
                    "Irritable Bowel Syndrome (IBS)",
                    "Gastritis",
                    "Appendicitis"
                ],
                "urgency": "moderate",
                "red_flags": ["severe abdominal pain", "blood in stool", "severe dehydration",
                            "pain in lower right abdomen"]
            },
            "pain": {
                "keywords": ["pain", "ache", "hurt", "sore", "discomfort", "tender"],
                "possible_conditions": [
                    "Muscle Strain",
                    "Inflammation",
                    "Injury",
                    "Arthritis",
                    "Infection"
                ],
                "urgency": "low",
                "red_flags": ["chest pain", "severe pain", "pain with swelling", 
                            "pain that worsens"]
            },
            "neurological": {
                "keywords": ["headache", "dizziness", "dizzy", "lightheaded", "confusion",
                           "numbness", "tingling", "weakness"],
                "possible_conditions": [
                    "Tension Headache",
                    "Migraine",
                    "Dehydration",
                    "Low Blood Sugar",
                    "Vertigo"
                ],
                "urgency": "moderate",
                "red_flags": ["sudden severe headache", "loss of consciousness", "seizure",
                            "sudden numbness", "difficulty speaking"]
            },
            "fatigue": {
                "keywords": ["tired", "exhausted", "fatigue", "weak", "no energy", "sleepy"],
                "possible_conditions": [
                    "Lack of Sleep",
                    "Anemia",
                    "Thyroid Disorder",
                    "Depression",
                    "Chronic Fatigue Syndrome"
                ],
                "urgency": "low",
                "red_flags": ["extreme fatigue with chest pain", "fatigue with shortness of breath"]
            }
        }
    
    def _detect_symptoms(self, symptoms_text: str) -> List[str]:
        """Detect which symptom categories are present."""
        symptoms_lower = symptoms_text.lower()
        detected = []
        
        for category, data in self.symptom_patterns.items():
            for keyword in data["keywords"]:
                if keyword in symptoms_lower:
                    if category not in detected:
                        detected.append(category)
                    break
        
        return detected
    
    def _check_red_flags(self, symptoms_text: str) -> List[str]:
        """Check for emergency red flag symptoms."""
        symptoms_lower = symptoms_text.lower()
        red_flags = []
        
        for category, data in self.symptom_patterns.items():
            for flag in data.get("red_flags", []):
                if flag.lower() in symptoms_lower:
                    red_flags.append(flag)
        
        return red_flags
    
    def _determine_urgency(self, detected_categories: List[str], red_flags: List[str]) -> str:
        """Determine urgency level of symptoms."""
        if red_flags:
            return "emergency"
        
        if not detected_categories:
            return "low"
        
        urgency_levels = [self.symptom_patterns[cat]["urgency"] 
                         for cat in detected_categories]
        
        if "high" in urgency_levels:
            return "high"
        elif "moderate" in urgency_levels and len(detected_categories) >= 2:
            return "high"
        elif "moderate" in urgency_levels:
            return "moderate"
        else:
            return "low"
    
    def _get_possible_conditions(self, detected_categories: List[str]) -> List[str]:
        """Get list of possible conditions based on symptoms."""
        conditions = set()
        
        for category in detected_categories:
            for condition in self.symptom_patterns[category]["possible_conditions"]:
                conditions.add(condition)
        
        return sorted(list(conditions))
    
    def _format_response(self, detected_categories: List[str], 
                        possible_conditions: List[str],
                        urgency: str, red_flags: List[str]) -> str:
        """Format the symptom analysis response."""
        
        response = "🩺 **Symptom Analysis**\n\n"
        
        # Detected symptom categories
        if detected_categories:
            response += f"**Detected Symptom Categories:**\n"
            for cat in detected_categories:
                response += f"• {cat.title()}\n"
            response += "\n"
        
        # Urgency level
        urgency_emojis = {
            "low": "🟢",
            "moderate": "🟡",
            "high": "🟠",
            "emergency": "🔴"
        }
        
        response += f"**Urgency Level:** {urgency_emojis[urgency]} {urgency.upper()}\n\n"
        
        # Red flags (if any)
        if red_flags:
            response += "⚠️ **EMERGENCY WARNING - RED FLAGS DETECTED:**\n"
            for flag in red_flags:
                response += f"• {flag}\n"
            response += "\n**ACTION REQUIRED:** Call emergency services (911) or go to the nearest emergency room immediately.\n\n"
        
        # Possible conditions
        if possible_conditions:
            response += f"**Possible Conditions (based on symptoms):**\n"
            for i, condition in enumerate(possible_conditions[:6], 1):
                response += f"{i}. {condition}\n"
            
            if len(possible_conditions) > 6:
                response += f"...and {len(possible_conditions) - 6} other possibilities\n"
            response += "\n"
        
        # Recommendations based on urgency
        response += "**Recommended Actions:**\n"
        
        if urgency == "emergency":
            response += "🚨 **SEEK IMMEDIATE MEDICAL ATTENTION**\n"
            response += "• Call 911 or emergency services\n"
            response += "• Go to the nearest emergency room\n"
            response += "• Do not drive yourself if possible\n"
        
        elif urgency == "high":
            response += "• Schedule an appointment with your doctor TODAY\n"
            response += "• Visit an urgent care center if your doctor is unavailable\n"
            response += "• Monitor symptoms closely\n"
            response += "• Seek emergency care if symptoms worsen\n"
        
        elif urgency == "moderate":
            response += "• Schedule an appointment with your doctor within 1-2 days\n"
            response += "• Monitor your symptoms\n"
            response += "• Rest and stay hydrated\n"
            response += "• Seek urgent care if symptoms worsen significantly\n"
        
        else:  # low urgency
            response += "• Monitor your symptoms over the next few days\n"
            response += "• Get adequate rest and stay hydrated\n"
            response += "• Consider over-the-counter remedies if appropriate\n"
            response += "• Schedule a doctor visit if symptoms persist or worsen\n"
        
        response += "\n"
        
        # General care tips
        response += "**General Self-Care:**\n"
        response += "• Stay well hydrated (drink plenty of water)\n"
        response += "• Get adequate rest\n"
        response += "• Maintain good nutrition\n"
        response += "• Monitor your temperature if you feel feverish\n"
        response += "• Keep track of symptoms and their progression\n\n"
        
        # Important disclaimer
        response += "⚠️ **Important Disclaimer:**\n"
        response += "This analysis is for informational purposes only and is NOT a medical diagnosis. "
        response += "It does not replace professional medical advice. Always consult with a qualified "
        response += "healthcare provider for proper diagnosis and treatment. If you're experiencing a "
        response += "medical emergency, call emergency services immediately.\n"
        
        return response
    
    def run(self, symptoms: str = None) -> str:
        """
        Analyze symptoms and provide recommendations.
        
        Args:
            symptoms: Description of symptoms
            
        Returns:
            Formatted symptom analysis
        """
        if not symptoms or not symptoms.strip():
            return ("Please describe your symptoms in detail. For example: "
                   "'I have a fever, cough, and body aches' or 'I'm experiencing "
                   "severe headache and nausea'")
        
        # Detect symptom categories
        detected_categories = self._detect_symptoms(symptoms)
        
        # Check for red flags
        red_flags = self._check_red_flags(symptoms)
        
        # Determine urgency
        urgency = self._determine_urgency(detected_categories, red_flags)
        
        # Get possible conditions
        possible_conditions = self._get_possible_conditions(detected_categories)
        
        # Store for visualization
        self.last_analysis = {
            "urgency": urgency,
            "symptoms": detected_categories,
            "conditions": possible_conditions,
            "red_flags": red_flags
        }
        
        # Format and return response
        return self._format_response(
            detected_categories,
            possible_conditions,
            urgency,
            red_flags
        )


# Global instance
symptom_checker = SymptomChecker()