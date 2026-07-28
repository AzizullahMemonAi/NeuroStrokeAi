class DiagnosisEngine:
    def __init__(self):
        pass

    def analyze_risk_factors(self, data):
        risk_factors = []
        warnings = []

        age = data.get('age', 0)
        if age > 60:
            risk_factors.append(f"Age ({age} years) - significantly increased risk after 55")
        elif age > 45:
            risk_factors.append(f"Age ({age} years) - moderately increased risk")

        if data.get('hypertension'):
            risk_factors.append("High BP - biggest risk factor for stroke")
            warnings.append("Your BP needs attention. See a doctor.")

        if data.get('heart_disease'):
            risk_factors.append("Heart disease - doubles stroke risk")
            warnings.append("Heart needs regular checkups")

        bmi = data.get('bmi', 0)
        if bmi >= 30:
            risk_factors.append(f"BMI ({bmi:.1f}) - Obesity significantly increases stroke risk")
        elif bmi >= 25:
            risk_factors.append(f"BMI ({bmi:.1f}) - Overweight increases risk")

        glucose = data.get('avg_glucose_level', 0)
        if glucose > 200:
            risk_factors.append(f"Blood sugar ({glucose:.1f}) - Very high, diabetes risk")
            warnings.append("Your blood sugar is very high. See a doctor.")
        elif glucose > 126:
            risk_factors.append(f"Blood sugar ({glucose:.1f}) - High, pre-diabetic range")

        smoking = data.get('smoking_status', '').lower()
        if 'current' in smoking or 'smokes' in smoking:
            risk_factors.append("Smoking - 2-4x higher stroke risk")
            warnings.append("Quitting smoking lowers your risk a lot")

        alcohol = data.get('alcohol_intake', '').lower()
        if 'frequent' in alcohol:
            risk_factors.append("Frequent alcohol consumption - increases blood pressure and stroke risk")

        activity = data.get('physical_activity', '').lower()
        if 'low' in activity or 'sedentary' in activity:
            risk_factors.append("Low physical activity - increases obesity and stroke risk")

        bp_sys = data.get('bp_systolic', 0)
        bp_dia = data.get('bp_diastolic', 0)
        if bp_sys > 140 or bp_dia > 90:
            risk_factors.append(f"Blood Pressure ({bp_sys:.0f}/{bp_dia:.0f}) - Stage 2 Hypertension")
        elif bp_sys > 130 or bp_dia > 80:
            risk_factors.append(f"Blood Pressure ({bp_sys:.0f}/{bp_dia:.0f}) - Stage 1 Hypertension")

        chol_hdl = data.get('cholesterol_hdl', 0)
        chol_ldl = data.get('cholesterol_ldl', 0)
        if chol_hdl > 0 and chol_hdl < 40:
            risk_factors.append(f"HDL Cholesterol ({chol_hdl:.0f}) - Low 'good' cholesterol increases risk")
        if chol_ldl > 160:
            risk_factors.append(f"LDL Cholesterol ({chol_ldl:.0f}) - High bad cholesterol")
            warnings.append("Your bad cholesterol is high. Change your diet.")

        if data.get('stroke_history'):
            risk_factors.append("Had a stroke before - high risk of another")
            warnings.append("History of stroke needs extra care and doctor visits")

        if data.get('family_history', '').lower() == 'yes':
            risk_factors.append("Family history of stroke - genetic predisposition")

        diet = data.get('dietary_habits', '').lower()
        if 'non-vegetarian' in diet or 'keto' in diet or 'paleo' in diet:
            if data.get('cholesterol_ldl', 0) > 130:
                risk_factors.append(f"Diet ({diet}) combined with high LDL - consider dietary changes")

        stress = data.get('stress_level', 0)
        if stress > 7:
            risk_factors.append(f"Stress level ({stress}/10) - chronic stress increases risk")

        return risk_factors, warnings

    def get_detailed_diagnosis(self, prediction_result, probability, risk_factors, warnings):
        if prediction_result == 1:
            diagnosis = "You have a high chance of stroke. Please see a doctor."
            severity = "CRITICAL" if probability > 0.6 else "MODERATE"
        else:
            diagnosis = "Your stroke risk is low. Keep up healthy habits."
            severity = "LOW"

        recommendations = []
        if 'Hypertension' in str(risk_factors) or any('Blood Pressure' in str(r) for r in risk_factors):
            recommendations.extend([
                "Monitor blood pressure daily",
                "Reduce salt intake to <5g per day",
                "Take prescribed BP medications regularly",
                "Consult cardiologist for BP management"
            ])

        if any('smok' in str(r).lower() for r in risk_factors):
            recommendations.extend([
                "Join a smoking cessation program",
                "Consider nicotine replacement therapy",
                "Avoid second-hand smoke exposure"
            ])

        if any('bmi' in str(r).lower() for r in risk_factors):
            recommendations.extend([
                "Target 5-10% weight loss to reduce risk",
                "Follow a structured diet plan (DASH/Mediterranean)",
                "Consult a nutritionist for personalized plan"
            ])

        if any('glucose' in str(r).lower() for r in risk_factors):
            recommendations.extend([
                "Monitor fasting blood glucose regularly",
                "Reduce sugar and refined carbohydrate intake",
                "Consult endocrinologist for diabetes screening"
            ])

        if any('cholesterol' in str(r).lower() for r in risk_factors):
            recommendations.extend([
                "Get lipid profile tested every 3-6 months",
                "Increase fiber intake (oats, legumes, vegetables)",
                "Include omega-3 rich foods (fish, flaxseeds)",
                "Consider statin therapy if prescribed"
            ])

        if any('activity' in str(r).lower() for r in risk_factors):
            recommendations.extend([
                "Start with 10-minute walks, gradually increase",
                "Aim for 150 minutes moderate exercise per week",
                "Include both cardio and strength training"
            ])

        recommendations.extend([
            "Get 7-8 hours of quality sleep daily",
            "Manage stress through meditation or yoga",
            "Stay hydrated - drink 8-10 glasses of water daily",
            "Regular health checkups every 6 months"
        ])

        recommendations = list(dict.fromkeys(recommendations))

        return {
            'diagnosis': diagnosis,
            'severity': severity,
            'probability': probability,
            'risk_factors': risk_factors,
            'warnings': warnings,
            'recommendations': recommendations[:10]
        }

    def get_lifestyle_guidance(self, risk_level):
        if risk_level == 'Critical':
            return {
                'diet': "Strict low-salt diet. No processed or fried food. Eat fruits, vegetables, and whole grains. Limit red meat.",
                'exercise': "Light walking only. Ask your doctor before any exercise. Walk 5-10 minutes twice a day.",
                'monitoring': "Check BP daily. Check sugar weekly. See a brain doctor soon.",
                'medications': "Take all medicines on time. Never skip a dose.",
                'checkups': "See doctor every 3 months."
            }
        elif risk_level == 'High':
            return {
                'diet': "Reduce salt. Eat more fruits, vegetables, and whole grains. Avoid sugary drinks.",
                'exercise': "Walk 30 minutes a day, 5 days a week. Start slow.",
                'monitoring': "Check BP 2-3 times a week. Check weight weekly.",
                'medications': "Take all medicines as prescribed. Use reminders.",
                'checkups': "See your doctor every 3-6 months."
            }
        elif risk_level == 'Moderate':
            return {
                'diet': "Eat healthy. Limit salt. Choose good fats. Eat more fish and nuts.",
                'exercise': "Stay active 30 minutes a day, 5 days a week.",
                'monitoring': "Get a health checkup once a year. Check BP monthly.",
                'medications': "Take medicines as told by your doctor.",
                'checkups': "Annual checkup. Keep up with dental visits."
            }
        else:
            return {
                'diet': "Eat a balanced diet. Drink plenty of water. Avoid processed food.",
                'exercise': "Stay active. Walk, jog, or do any activity you enjoy for 30 mins a day.",
                'monitoring': "Regular health checkups. Check BP once a year after age 40.",
                'medications': "Take vitamins or medicines as advised.",
                'checkups': "Annual checkup. Know your family health history."
            }
