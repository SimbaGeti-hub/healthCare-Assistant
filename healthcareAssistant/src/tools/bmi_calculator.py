"""
BMI Calculator Tool
Calculates Body Mass Index and provides health recommendations.
"""

from typing import Dict


class BMICalculator:
    """Calculates BMI and provides health guidance."""
    
    def __init__(self):
        """Initialize BMI calculator."""
        self.bmi_categories = self._load_bmi_categories()
        self.last_calculation = {}  # For visualization
    
    def _load_bmi_categories(self) -> Dict:
        """Load BMI category definitions."""
        return {
            "underweight": {
                "range": (0, 18.5),
                "name": "Underweight",
                "color": "🔵",
                "health_risks": [
                    "Weakened immune system",
                    "Nutritional deficiencies",
                    "Osteoporosis risk",
                    "Decreased muscle strength"
                ],
                "recommendations": [
                    "Consult with a healthcare provider or nutritionist",
                    "Increase caloric intake with nutrient-dense foods",
                    "Include strength training exercises",
                    "Monitor for underlying health conditions"
                ]
            },
            "normal": {
                "range": (18.5, 25),
                "name": "Normal Weight",
                "color": "🟢",
                "health_risks": [
                    "Lowest risk category for weight-related health issues"
                ],
                "recommendations": [
                    "Maintain current healthy habits",
                    "Continue balanced diet and regular exercise",
                    "Regular health check-ups",
                    "Stay hydrated and get adequate sleep"
                ]
            },
            "overweight": {
                "range": (25, 30),
                "name": "Overweight",
                "color": "🟡",
                "health_risks": [
                    "Increased risk of heart disease",
                    "Higher chance of developing type 2 diabetes",
                    "Elevated blood pressure risk",
                    "Joint problems"
                ],
                "recommendations": [
                    "Aim for gradual weight loss (1-2 lbs per week)",
                    "Increase physical activity to 150+ minutes per week",
                    "Focus on portion control and balanced meals",
                    "Consult healthcare provider for personalized plan"
                ]
            },
            "obesity_1": {
                "range": (30, 35),
                "name": "Obesity Class I",
                "color": "🟠",
                "health_risks": [
                    "Significantly increased risk of heart disease",
                    "Type 2 diabetes risk",
                    "High blood pressure",
                    "Sleep apnea",
                    "Certain cancers"
                ],
                "recommendations": [
                    "Consult healthcare provider for comprehensive weight management",
                    "Consider working with registered dietitian",
                    "Structured exercise program (start slowly)",
                    "May benefit from behavioral therapy",
                    "Regular monitoring of blood pressure and blood sugar"
                ]
            },
            "obesity_2": {
                "range": (35, 40),
                "name": "Obesity Class II",
                "color": "🔴",
                "health_risks": [
                    "Severely increased health risks",
                    "High risk of cardiovascular disease",
                    "Type 2 diabetes complications",
                    "Liver disease",
                    "Respiratory problems"
                ],
                "recommendations": [
                    "Medical supervision strongly recommended",
                    "Comprehensive health screening",
                    "Consider medical weight management programs",
                    "May be candidate for weight loss medication",
                    "Evaluate for bariatric surgery eligibility"
                ]
            },
            "obesity_3": {
                "range": (40, float('inf')),
                "name": "Obesity Class III",
                "color": "🔴",
                "health_risks": [
                    "Extremely high health risks",
                    "Severe risk of heart disease and stroke",
                    "Multiple health complications likely",
                    "Significantly reduced life expectancy"
                ],
                "recommendations": [
                    "Immediate medical consultation required",
                    "Comprehensive medical evaluation",
                    "Consider bariatric surgery consultation",
                    "Multidisciplinary treatment approach",
                    "Close medical supervision essential"
                ]
            }
        }
    
    def _calculate_bmi(self, weight_kg: float, height_m: float) -> float:
        """Calculate BMI using metric formula."""
        return weight_kg / (height_m ** 2)
    
    def _get_category(self, bmi: float) -> Dict:
        """Determine BMI category."""
        for category_key, category_data in self.bmi_categories.items():
            min_bmi, max_bmi = category_data["range"]
            if min_bmi <= bmi < max_bmi:
                return {
                    "key": category_key,
                    "name": category_data["name"],
                    "color": category_data["color"],
                    "range": f"{min_bmi} - {max_bmi}",
                    "health_risks": category_data["health_risks"],
                    "recommendations": category_data["recommendations"]
                }
        
        # Default to obesity class 3 if BMI is extremely high
        return {
            "key": "obesity_3",
            "name": self.bmi_categories["obesity_3"]["name"],
            "color": self.bmi_categories["obesity_3"]["color"],
            "range": "≥ 40",
            "health_risks": self.bmi_categories["obesity_3"]["health_risks"],
            "recommendations": self.bmi_categories["obesity_3"]["recommendations"]
        }
    
    def _calculate_healthy_weight_range(self, height_cm: float) -> tuple:
        """Calculate healthy weight range for given height."""
        height_m = height_cm / 100
        
        # Healthy BMI range is 18.5 to 24.9
        min_healthy_weight = 18.5 * (height_m ** 2)
        max_healthy_weight = 24.9 * (height_m ** 2)
        
        return (min_healthy_weight, max_healthy_weight)
    
    def _format_response(self, bmi: float, category: Dict, 
                        weight_kg: float, height_cm: float,
                        healthy_min: float, healthy_max: float) -> str:
        """Format the BMI calculation response."""
        
        response = "📊 **BMI Calculation Results**\n\n"
        
        # Basic info
        response += f"**Your Measurements:**\n"
        response += f"• Height: {height_cm} cm ({height_cm/2.54:.1f} inches)\n"
        response += f"• Weight: {weight_kg} kg ({weight_kg*2.205:.1f} lbs)\n\n"
        
        # BMI result
        response += f"**Your BMI:** {bmi:.1f}\n"
        response += f"**Category:** {category['color']} {category['name']}\n"
        response += f"**BMI Range for this category:** {category['range']}\n\n"
        
        # Healthy weight range
        response += f"**Healthy Weight Range (for your height):**\n"
        response += f"• {healthy_min:.1f} - {healthy_max:.1f} kg\n"
        response += f"• {healthy_min*2.205:.1f} - {healthy_max*2.205:.1f} lbs\n\n"
        
        # Weight difference
        if bmi < 18.5:
            weight_to_gain = healthy_min - weight_kg
            response += f"💡 **To reach healthy range:** Gain approximately {weight_to_gain:.1f} kg ({weight_to_gain*2.205:.1f} lbs)\n\n"
        elif bmi > 25:
            weight_to_lose = weight_kg - healthy_max
            response += f"💡 **To reach healthy range:** Lose approximately {weight_to_lose:.1f} kg ({weight_to_lose*2.205:.1f} lbs)\n\n"
        else:
            response += f"✅ **You are within the healthy weight range!**\n\n"
        
        # Health risks
        response += f"**Health Considerations:**\n"
        for risk in category["health_risks"]:
            response += f"• {risk}\n"
        response += "\n"
        
        # Recommendations
        response += f"**Recommendations:**\n"
        for rec in category["recommendations"]:
            response += f"• {rec}\n"
        response += "\n"
        
        # General healthy living tips
        response += "**General Health Tips:**\n"
        response += "• Aim for 150 minutes of moderate exercise per week\n"
        response += "• Eat a balanced diet rich in fruits, vegetables, and whole grains\n"
        response += "• Stay hydrated (8-10 glasses of water daily)\n"
        response += "• Get 7-9 hours of quality sleep\n"
        response += "• Manage stress through relaxation techniques\n"
        response += "• Avoid smoking and limit alcohol consumption\n\n"
        
        # Important notes
        response += "📌 **Important Notes:**\n"
        response += "• BMI is a screening tool, not a diagnostic measure\n"
        response += "• It doesn't account for muscle mass, bone density, or body composition\n"
        response += "• Athletes and very muscular individuals may have high BMI despite being healthy\n"
        response += "• Age, sex, and ethnicity can affect BMI interpretation\n"
        response += "• Always consult healthcare professionals for personalized advice\n\n"
        
        # Disclaimer
        response += "⚠️ **Medical Disclaimer:**\n"
        response += ("This BMI calculation is for general informational purposes only. "
                    "It does not constitute medical advice and should not replace "
                    "consultation with qualified healthcare professionals. For accurate "
                    "health assessment, please consult your doctor.")
        
        return response
    
    def run(self, weight_kg: float = None, height_cm: float = None) -> str:
        """
        Calculate BMI and provide health recommendations.
        
        Args:
            weight_kg: Weight in kilograms
            height_cm: Height in centimeters
            
        Returns:
            Formatted BMI analysis
        """
        # Validate inputs
        if weight_kg is None or height_cm is None:
            return ("Please provide both weight and height.\n"
                   "Example: 'Calculate my BMI: I weigh 70kg and I'm 175cm tall'\n"
                   "Or: 'My weight is 154 lbs and height is 5 feet 9 inches'")
        
        # Validate ranges
        if weight_kg <= 0 or weight_kg > 500:
            return "⚠️ Invalid weight. Please provide weight in kg (typically 20-500 kg)"
        
        if height_cm <= 0 or height_cm > 300:
            return "⚠️ Invalid height. Please provide height in cm (typically 50-300 cm)"
        
        # Convert height to meters
        height_m = height_cm / 100
        
        # Calculate BMI
        bmi = self._calculate_bmi(weight_kg, height_m)
        
        # Get category
        category = self._get_category(bmi)
        
        # Calculate healthy weight range
        healthy_min, healthy_max = self._calculate_healthy_weight_range(height_cm)
        
        # Store data for visualization
        self.last_calculation = {
            "bmi": bmi,
            "category": category['name'],
            "weight": weight_kg,
            "height": height_cm,
            "healthy_min": healthy_min,
            "healthy_max": healthy_max
        }
        
        # Format and return response
        return self._format_response(
            bmi, 
            category, 
            weight_kg, 
            height_cm,
            healthy_min, 
            healthy_max
        )


# Global instance
bmi_calculator = BMICalculator()