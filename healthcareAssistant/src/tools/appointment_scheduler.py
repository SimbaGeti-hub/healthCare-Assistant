"""
Appointment Scheduler Tool
Helps users schedule and manage medical appointments.
"""

from typing import Dict
from datetime import datetime, timedelta
from pydantic import BaseModel, Field
from src.utils.logger import logger


class AppointmentInput(BaseModel):
    """Input schema for appointment scheduler."""
    appointment_type: str = Field(description="Type of appointment (e.g., general checkup, specialist)")
    preferred_date: str = Field(default="", description="Preferred date for appointment")
    urgency: str = Field(default="routine", description="Urgency level: routine, soon, urgent")


class AppointmentScheduler:
    """Tool for helping schedule medical appointments."""
    
    def __init__(self):
        """Initialize the appointment scheduler."""
        self.name = "appointment_scheduler"
        self.description = """Helps users schedule medical appointments and provides guidance 
        on appointment preparation. Use this tool when users want to schedule appointments or 
        ask about when to see a doctor."""
        
        self.appointment_types = {
            "general checkup": {
                "recommended_frequency": "Annually",
                "typical_duration": "30-45 minutes",
                "preparation": [
                    "List current medications and supplements",
                    "Note any new symptoms or concerns",
                    "Bring your insurance card and ID",
                    "Prepare questions for your doctor",
                    "Fast if blood work is expected (confirm with office)"
                ]
            },
            "specialist": {
                "recommended_frequency": "As referred or needed",
                "typical_duration": "45-60 minutes",
                "preparation": [
                    "Bring referral from primary care doctor",
                    "Gather relevant medical records",
                    "List all current symptoms",
                    "Bring list of current medications",
                    "Prepare detailed history of the condition"
                ]
            },
            "dental": {
                "recommended_frequency": "Every 6 months",
                "typical_duration": "30-60 minutes",
                "preparation": [
                    "Brush and floss before appointment",
                    "List any dental concerns or pain",
                    "Inform about medications you're taking",
                    "Bring insurance information",
                    "Note any changes in medical history"
                ]
            },
            "eye exam": {
                "recommended_frequency": "Every 1-2 years",
                "typical_duration": "30-60 minutes",
                "preparation": [
                    "Bring current glasses or contacts",
                    "List any vision changes",
                    "Bring list of medications",
                    "Don't wear contact lenses 24h before (if specified)",
                    "Bring sunglasses (pupils may be dilated)"
                ]
            },
            "gynecological": {
                "recommended_frequency": "Annually",
                "typical_duration": "30-45 minutes",
                "preparation": [
                    "Schedule between periods if possible",
                    "Avoid intercourse 24-48h before",
                    "List menstrual cycle information",
                    "Prepare questions about reproductive health",
                    "Bring list of medications"
                ]
            },
            "physical therapy": {
                "recommended_frequency": "As prescribed",
                "typical_duration": "45-60 minutes",
                "preparation": [
                    "Wear comfortable, loose-fitting clothes",
                    "Bring list of current medications",
                    "Note activities that worsen pain",
                    "Bring any relevant imaging results",
                    "Prepare questions about exercises"
                ]
            }
        }
    
    def _get_timeframe(self, urgency: str) -> str:
        """Get recommended timeframe based on urgency."""
        timeframes = {
            "urgent": "within 24-48 hours",
            "soon": "within 1-2 weeks",
            "routine": "within 2-4 weeks"
        }
        return timeframes.get(urgency.lower(), "within 2-4 weeks")
    
    def _get_urgency_guidance(self, urgency: str) -> str:
        """Get guidance based on urgency level."""
        guidance = {
            "urgent": """
**🚨 Urgent Situations:**
If you're experiencing severe symptoms, please:
- Call emergency services (911/local emergency number) for life-threatening emergencies
- Visit the emergency room for serious conditions
- Contact your doctor's office immediately
- Visit urgent care for non-life-threatening urgent needs
""",
            "soon": """
**⚡ Schedule Soon:**
For conditions that need attention but aren't emergencies:
- Call your doctor's office for next available appointment
- Explain the urgency of your symptoms
- Ask about cancellation list if wait is long
- Consider urgent care if symptoms worsen
""",
            "routine": """
**📅 Routine Scheduling:**
For preventive care and routine checkups:
- Schedule at least 2-4 weeks in advance
- Choose a time that works with your schedule
- Consider scheduling annual checkups in advance
- Set reminders for regular preventive screenings
"""
        }
        return guidance.get(urgency.lower(), guidance["routine"])
    
    def run(self, appointment_type: str, preferred_date: str = "", urgency: str = "routine") -> str:
        """
        Provide appointment scheduling guidance.
        
        Args:
            appointment_type: Type of appointment
            preferred_date: Preferred date (optional)
            urgency: Urgency level
            
        Returns:
            Formatted scheduling guidance
        """
        logger.info(f"Scheduling guidance for: {appointment_type} ({urgency})")
        
        try:
            # Normalize appointment type
            appt_type = appointment_type.lower().strip()
            
            # Find matching appointment type
            appt_info = None
            for key, info in self.appointment_types.items():
                if key in appt_type or appt_type in key:
                    appt_info = info
                    appt_type_name = key.title()
                    break
            
            if not appt_info:
                appt_info = self.appointment_types["general checkup"]
                appt_type_name = appointment_type.title()
            
            # Get timeframe and guidance
            timeframe = self._get_timeframe(urgency)
            urgency_guidance = self._get_urgency_guidance(urgency)
            
            # Build response
            response = [
                f"📅 **Appointment Scheduling Guide: {appt_type_name}**\n",
                urgency_guidance,
                f"\n**Recommended Timeframe:** {timeframe}\n",
                f"\n**Recommended Frequency:** {appt_info['recommended_frequency']}",
                f"\n**Typical Duration:** {appt_info['typical_duration']}",
                "\n\n**How to Schedule:**"
            ]
            
            scheduling_steps = [
                "Call your healthcare provider's office directly",
                "Use their online patient portal if available",
                "Explain the reason for your visit",
                f"Request an appointment {timeframe}",
                "Confirm your insurance coverage",
                "Ask about any required preparations"
            ]
            
            for i, step in enumerate(scheduling_steps, 1):
                response.append(f"\n{i}. {step}")
            
            response.append("\n\n**Preparation Checklist:**")
            for item in appt_info['preparation']:
                response.append(f"\n✓ {item}")
            
            if preferred_date:
                try:
                    date_obj = datetime.strptime(preferred_date, "%Y-%m-%d")
                    response.append(f"\n\n**Your Preferred Date:** {date_obj.strftime('%B %d, %Y')}")
                    
                    # Check if date is reasonable
                    days_until = (date_obj - datetime.now()).days
                    if days_until < 0:
                        response.append("\n⚠️ This date is in the past. Please choose a future date.")
                    elif days_until < 2 and urgency == "routine":
                        response.append("\n⚠️ Short notice - availability may be limited.")
                except:
                    response.append(f"\n**Preferred Date:** {preferred_date} (please confirm with provider)")
            
            response.extend([
                "\n\n**Important Reminders:**",
                "\n- Arrive 10-15 minutes early for paperwork",
                "\n- Bring your insurance card and photo ID",
                "\n- Have your pharmacy information ready",
                "\n- Write down questions beforehand",
                "\n- Consider bringing someone for support if needed",
                "\n\n**Cancellation Policy:**",
                "\nMost offices require 24-48 hours notice for cancellations. ",
                "Late cancellations may result in fees. Always confirm the specific policy with your provider.\n"
            ])
            
            result = "".join(response)
            logger.info(f"Scheduling guidance provided for {appointment_type}")
            return result
            
        except Exception as e:
            logger.error(f"Error in appointment scheduler: {str(e)}")
            return "I encountered an error while preparing scheduling information. Please contact your healthcare provider directly."
    
    def get_schema(self) -> Dict:
        """Get the tool schema for LangChain."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "appointment_type": {
                        "type": "string",
                        "description": "Type of medical appointment (e.g., general checkup, specialist, dental)"
                    },
                    "preferred_date": {
                        "type": "string",
                        "description": "Preferred appointment date in YYYY-MM-DD format (optional)"
                    },
                    "urgency": {
                        "type": "string",
                        "description": "Urgency level: routine, soon, or urgent",
                        "enum": ["routine", "soon", "urgent"]
                    }
                },
                "required": ["appointment_type"]
            }
        }


# Create instance
appointment_scheduler = AppointmentScheduler()