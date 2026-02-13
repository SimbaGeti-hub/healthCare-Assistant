"""
Medication Information Tool
Provides detailed information about medications.
"""

from typing import Dict
from pydantic import BaseModel, Field
from src.utils.logger import logger


class MedicationInput(BaseModel):
    """Input schema for medication information."""
    medication_name: str = Field(description="Name of the medication")


class MedicationInfo:
    """Tool for providing medication information."""
    
    def __init__(self):
        """Initialize the medication info tool."""
        self.name = "medication_info"
        self.description = """Provides comprehensive information about medications including 
        uses, dosage, side effects, and interactions. Use this tool when users ask about 
        specific medications or drugs."""
        
        # Simplified medication database
        self.medications = {
            "ibuprofen": {
                "generic_name": "Ibuprofen",
                "brand_names": ["Advil", "Motrin", "Nurofen"],
                "class": "NSAID (Non-Steroidal Anti-Inflammatory Drug)",
                "uses": [
                    "Pain relief (headaches, dental pain, menstrual cramps)",
                    "Fever reduction",
                    "Inflammation reduction (arthritis, injuries)"
                ],
                "common_dosage": "200-400mg every 4-6 hours as needed (adults)",
                "max_daily": "1200mg without prescription, 3200mg with prescription",
                "side_effects": [
                    "Upset stomach, nausea",
                    "Heartburn",
                    "Dizziness",
                    "Mild headache"
                ],
                "serious_effects": [
                    "Stomach bleeding or ulcers",
                    "Kidney problems",
                    "Heart attack or stroke (with long-term use)",
                    "Allergic reactions"
                ],
                "interactions": [
                    "Blood thinners (warfarin)",
                    "Other NSAIDs",
                    "Corticosteroids",
                    "Certain blood pressure medications"
                ],
                "precautions": [
                    "Take with food or milk to reduce stomach upset",
                    "Avoid if you have stomach ulcers",
                    "Use cautiously with kidney disease",
                    "Avoid in late pregnancy"
                ]
            },
            "acetaminophen": {
                "generic_name": "Acetaminophen (Paracetamol)",
                "brand_names": ["Tylenol", "Panadol"],
                "class": "Analgesic and Antipyretic",
                "uses": [
                    "Pain relief (mild to moderate)",
                    "Fever reduction"
                ],
                "common_dosage": "325-650mg every 4-6 hours (adults)",
                "max_daily": "3000-4000mg per day",
                "side_effects": [
                    "Generally well-tolerated",
                    "Rare: skin rash",
                    "Nausea (uncommon)"
                ],
                "serious_effects": [
                    "Liver damage (with overdose or chronic high doses)",
                    "Severe allergic reactions (rare)"
                ],
                "interactions": [
                    "Alcohol (increases liver damage risk)",
                    "Warfarin (may enhance blood-thinning)",
                    "Other medications containing acetaminophen"
                ],
                "precautions": [
                    "Do not exceed maximum daily dose",
                    "Check other medications for acetaminophen",
                    "Use cautiously with liver disease",
                    "Avoid or limit alcohol consumption"
                ]
            },
            "aspirin": {
                "generic_name": "Aspirin (Acetylsalicylic Acid)",
                "brand_names": ["Bayer", "Bufferin", "Ecotrin"],
                "class": "NSAID and Antiplatelet Agent",
                "uses": [
                    "Pain relief",
                    "Fever reduction",
                    "Anti-inflammatory",
                    "Heart attack and stroke prevention (low dose)"
                ],
                "common_dosage": "325-650mg every 4 hours for pain; 81-325mg daily for heart protection",
                "max_daily": "4000mg for pain relief",
                "side_effects": [
                    "Upset stomach",
                    "Heartburn",
                    "Nausea",
                    "Easy bruising"
                ],
                "serious_effects": [
                    "Stomach bleeding",
                    "Increased bleeding risk",
                    "Reye's syndrome (in children)",
                    "Allergic reactions"
                ],
                "interactions": [
                    "Blood thinners",
                    "Other NSAIDs",
                    "Corticosteroids",
                    "Certain diabetes medications"
                ],
                "precautions": [
                    "Not for children with viral infections",
                    "Take with food",
                    "Avoid with bleeding disorders",
                    "Tell doctors before surgery"
                ]
            },
            "metformin": {
                "generic_name": "Metformin",
                "brand_names": ["Glucophage", "Fortamet", "Glumetza"],
                "class": "Biguanide (Diabetes Medication)",
                "uses": [
                    "Type 2 diabetes management",
                    "Polycystic ovary syndrome (PCOS)",
                    "Prediabetes prevention"
                ],
                "common_dosage": "500-1000mg twice daily with meals",
                "max_daily": "2550mg per day",
                "side_effects": [
                    "Diarrhea",
                    "Nausea",
                    "Upset stomach",
                    "Metallic taste"
                ],
                "serious_effects": [
                    "Lactic acidosis (rare but serious)",
                    "Vitamin B12 deficiency (long-term use)",
                    "Low blood sugar (when combined with other diabetes meds)"
                ],
                "interactions": [
                    "Contrast dye (used in imaging)",
                    "Alcohol",
                    "Other diabetes medications",
                    "Certain blood pressure medications"
                ],
                "precautions": [
                    "Take with meals to reduce GI side effects",
                    "Monitor kidney function",
                    "Stop before certain medical procedures",
                    "Limit alcohol consumption"
                ]
            },
            "lisinopril": {
                "generic_name": "Lisinopril",
                "brand_names": ["Prinivil", "Zestril"],
                "class": "ACE Inhibitor (Blood Pressure Medication)",
                "uses": [
                    "High blood pressure (hypertension)",
                    "Heart failure",
                    "Post-heart attack treatment"
                ],
                "common_dosage": "10-40mg once daily",
                "max_daily": "80mg per day",
                "side_effects": [
                    "Dry cough",
                    "Dizziness",
                    "Headache",
                    "Fatigue"
                ],
                "serious_effects": [
                    "Angioedema (swelling of face/throat)",
                    "High potassium levels",
                    "Kidney problems",
                    "Low blood pressure"
                ],
                "interactions": [
                    "Potassium supplements",
                    "NSAIDs",
                    "Lithium",
                    "Other blood pressure medications"
                ],
                "precautions": [
                    "Do not use during pregnancy",
                    "Monitor kidney function",
                    "Stay hydrated",
                    "Rise slowly from sitting/lying position"
                ]
            }
        }
    
    def run(self, medication_name: str) -> str:
        """
        Get information about a medication.
        
        Args:
            medication_name: Name of the medication
            
        Returns:
            Formatted medication information
        """
        logger.info(f"Looking up medication: {medication_name}")
        
        try:
            # Normalize medication name
            med_name = medication_name.lower().strip()
            
            # Search for medication
            med_info = None
            for key, info in self.medications.items():
                if key == med_name or med_name in [b.lower() for b in info.get("brand_names", [])]:
                    med_info = info
                    break
            
            if not med_info:
                return self._generate_generic_response(medication_name)
            
            # Format response
            response = [
                f"💊 **Medication Information: {med_info['generic_name']}**\n",
                f"**Brand Names:** {', '.join(med_info['brand_names'])}\n",
                f"**Drug Class:** {med_info['class']}\n",
                "\n**Common Uses:**"
            ]
            
            for use in med_info['uses']:
                response.append(f"\n- {use}")
            
            response.extend([
                f"\n\n**Typical Dosage:** {med_info['common_dosage']}",
                f"\n**Maximum Daily Dose:** {med_info['max_daily']}",
                "\n\n**Common Side Effects:**"
            ])
            
            for effect in med_info['side_effects']:
                response.append(f"\n- {effect}")
            
            response.append("\n\n**Serious Side Effects (Seek Medical Attention):**")
            for effect in med_info['serious_effects']:
                response.append(f"\n- {effect}")
            
            response.append("\n\n**Drug Interactions:**")
            for interaction in med_info['interactions']:
                response.append(f"\n- {interaction}")
            
            response.append("\n\n**Important Precautions:**")
            for precaution in med_info['precautions']:
                response.append(f"\n- {precaution}")
            
            response.extend([
                "\n\n**⚠️ Important Disclaimer:**",
                "\nThis information is for educational purposes only and does not replace professional medical advice. ",
                "Always follow your healthcare provider's instructions for medication use. Dosages may vary based on ",
                "your specific condition, age, and other factors. Never start, stop, or change medication without ",
                "consulting your healthcare provider.\n"
            ])
            
            result = "".join(response)
            logger.info(f"Medication information retrieved for: {medication_name}")
            return result
            
        except Exception as e:
            logger.error(f"Error retrieving medication info: {str(e)}")
            return f"I encountered an error while looking up information about {medication_name}. Please try again."
    
    def _generate_generic_response(self, medication_name: str) -> str:
        """Generate a generic response for medications not in the database."""
        return f"""💊 **Medication: {medication_name}**

I don't have detailed information about {medication_name} in my current database. However, I can provide general guidance:

**General Medication Safety:**
- Always take medications exactly as prescribed by your healthcare provider
- Read the medication guide and label carefully
- Be aware of potential side effects
- Inform your doctor about all medications you're taking
- Store medications properly
- Don't share prescription medications

**To Learn More About {medication_name}:**
- Consult your pharmacist - they are medication experts
- Ask your healthcare provider for detailed information
- Check the medication package insert
- Visit reliable sources like FDA.gov or your country's health authority

**⚠️ Important:** Never start a new medication without consulting a healthcare professional. If you're experiencing concerning symptoms while taking this medication, contact your healthcare provider immediately.
"""
    
    def get_schema(self) -> Dict:
        """Get the tool schema for LangChain."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "medication_name": {
                        "type": "string",
                        "description": "Name of the medication (generic or brand name)"
                    }
                },
                "required": ["medication_name"]
            }
        }


# Create instance
medication_info = MedicationInfo()