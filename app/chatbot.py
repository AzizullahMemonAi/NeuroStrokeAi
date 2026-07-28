import re

class StrokeChatbot:
    def __init__(self):
        self.responses = self._build_responses()

    def _build_responses(self):
        return {
            'symptoms': (
                "Common stroke symptoms include:\n"
                "• FACE DROOPING - One side of the face droops or is numb\n"
                "• ARM WEAKNESS - One arm is weak or numb\n"
                "• SPEECH DIFFICULTY - Slurred speech or trouble speaking\n"
                "• TIME TO CALL EMERGENCY - If you see any of these, call immediately!\n\n"
                "Other symptoms: sudden confusion, trouble seeing, severe headache, dizziness, loss of balance."
            ),
            'cause': (
                "Stroke causes & risk factors:\n"
                "• High blood pressure (hypertension) - #1 cause\n"
                "• Smoking & tobacco use\n"
                "• Diabetes & high blood sugar\n"
                "• High cholesterol\n"
                "• Obesity & physical inactivity\n"
                "• Heart disease (atrial fibrillation)\n"
                "• Age (risk increases after 55)\n"
                "• Family history of stroke"
            ),
            'prevention': (
                "How to prevent stroke:\n"
                "• Control blood pressure (keep below 120/80)\n"
                "• Quit smoking immediately\n"
                "• Exercise 30 min/day, 5 days/week\n"
                "• Healthy diet: low salt, low fat, high fiber\n"
                "• Maintain healthy weight (BMI 18.5-24.9)\n"
                "• Limit alcohol consumption\n"
                "• Manage diabetes & cholesterol\n"
                "• Regular health checkups"
            ),
            'treatment': (
                "Stroke treatment depends on type and timing:\n\n"
                "EMERGENCY (First Hours):\n"
                "• Clot-dissolving drugs (tPA) within 3-4.5 hours\n"
                "• Mechanical thrombectomy to remove clots\n\n"
                "RECOVERY & REHABILITATION:\n"
                "• Physical therapy for movement\n"
                "• Speech therapy for communication\n"
                "• Occupational therapy for daily tasks\n"
                "• Medications to prevent recurrence:\n"
                "  - Antiplatelets (Aspirin, Clopidogrel)\n"
                "  - Anticoagulants (Warfarin, Apixaban)\n"
                "  - Blood pressure & cholesterol meds\n\n"
                "⚠️ IMPORTANT: Always consult a doctor for proper treatment!"
            ),
            'bmi': (
                "BMI (Body Mass Index) categories:\n"
                "• Underweight: < 18.5\n"
                "• Normal: 18.5 - 24.9\n"
                "• Overweight: 25 - 29.9\n"
                "• Obese: ≥ 30\n\n"
                "High BMI increases stroke risk significantly. "
                "Even 5-10% weight loss can reduce your risk!"
            ),
            'blood_pressure': (
                "Blood Pressure Categories:\n"
                "• Normal: < 120/80 mmHg\n"
                "• Elevated: 120-129/< 80\n"
                "• Stage 1 HTN: 130-139/80-89\n"
                "• Stage 2 HTN: ≥ 140/≥ 90\n"
                "• Crisis: ≥ 180/≥ 120\n\n"
                "High BP is the #1 cause of stroke. "
                "Monitor regularly and keep it under control!"
            ),
            'diet': (
                "Stroke-Prevention Diet Recommendations:\n"
                "• Eat more: fruits, vegetables, whole grains, fish\n"
                "• Eat less: salt (<5g/day), saturated fats, sugar\n"
                "• DASH diet is highly recommended\n"
                "• Mediterranean diet reduces stroke risk\n"
                "• Foods rich in potassium, magnesium, fiber\n"
                "• Limit red meat and processed foods"
            ),
            'exercise': (
                "Exercise Recommendations:\n"
                "• 150 minutes moderate aerobic activity/week\n"
                "  OR 75 minutes vigorous activity/week\n"
                "• Walking, swimming, cycling are excellent\n"
                "• Strength training 2x/week\n"
                "• Start slow if you're inactive\n"
                "• Even 10-minute walks help reduce risk!"
            ),
            'recovery': (
                "Stroke Recovery Timeline:\n"
                "• First 3 months: Fastest improvement period\n"
                "• 6-12 months: Continued improvement with therapy\n"
                "• 1-2 years: Ongoing recovery possible\n"
                "• Long-term: Maintenance & prevention\n\n"
                "Factors affecting recovery:\n"
                "• Age & overall health\n"
                "• How fast treatment was received\n"
                "• Type & location of stroke\n"
                "• Consistency with rehabilitation"
            ),
            'emergency': (
                "STROKE EMERGENCY - ACT FAST!\n\n"
                "Call emergency services (911/112/ambulance) IMMEDIATELY if:\n"
                "• Face drooping on one side\n"
                "• Arm weakness or numbness\n"
                "• Speech difficulty (slurred, can't speak)\n"
                "• Sudden severe headache\n"
                "• Sudden vision loss\n"
                "• Sudden dizziness or loss of balance\n\n"
                "DO NOT:\n"
                "- Wait to see if symptoms go away\n"
                "- Drive yourself to the hospital\n"
                "- Take aspirin without doctor's orders\n"
                "- Eat or drink anything\n\n"
                "TIME IS BRAIN - Every minute counts!"
            ),
            'hello': (
                "Hello! I'm your Health Assistant.\n"
                "I can help you with:\n"
                "• Stroke symptoms & warning signs\n"
                "• Risk factors & causes\n"
                "• Prevention tips & diet advice\n"
                "• Treatment options\n"
                "• Recovery & rehabilitation\n"
                "• Emergency response\n\n"
                "What would you like to know about?"
            ),
            'default': (
                "I can help with health questions. Ask me about:\n"
                "• Symptoms - warning signs of stroke\n"
                "• Causes - what increases your risk\n"
                "• Prevention - how to reduce risk\n"
                "• Treatment - medical options available\n"
                "• Diet - what foods help prevent stroke\n"
                "• Exercise - physical activity recommendations\n"
                "• BMI & Blood Pressure - health indicators\n"
                "• Recovery - rehabilitation process\n"
                "• Emergency - when to call for help\n\n"
                "What would you like to ask?"
            )
        }

    def get_response(self, message):
        if not message or not message.strip():
            return self.responses['default']

        msg = message.lower().strip()

        if any(word in msg for word in ['hi', 'hello', 'hey', 'salam', 'assalam', 'help']):
            return self.responses['hello']

        if any(word in msg for word in ['symptom', 'sign', 'warning', 'face', 'arm', 'speech', 'numb', 'dizzy']):
            return self.responses['symptoms']

        if any(word in msg for word in ['cause', 'risk', 'factor', 'why', 'reason']):
            return self.responses['cause']

        if any(word in msg for word in ['prevent', 'prevention', 'avoid', 'reduce', 'protect']):
            return self.responses['prevention']

        if any(word in msg for word in ['treat', 'treatment', 'medication', 'medicine', 'drug', 'therapy', 'cure']):
            return self.responses['treatment']

        if any(word in msg for word in ['bmi', 'weight', 'obese', 'overweight']):
            return self.responses['bmi']

        if any(word in msg for word in ['blood pressure', 'bp', 'hypertension', 'pressure']):
            return self.responses['blood_pressure']

        if any(word in msg for word in ['diet', 'food', 'eat', 'nutrition', 'dash', 'mediterranean']):
            return self.responses['diet']

        if any(word in msg for word in ['exercise', 'workout', 'walk', 'run', 'physical', 'activity', 'gym']):
            return self.responses['exercise']

        if any(word in msg for word in ['recover', 'recovery', 'rehab', 'rehabilitation', 'after']):
            return self.responses['recovery']

        if any(word in msg for word in ['emergency', 'urgent', 'call', 'ambulance', 'fast', 'immediate', '911', '112']):
            return self.responses['emergency']

        if any(word in msg for word in ['thank', 'thanks', 'shukria', 'ok']):
            return "You're welcome! Stay healthy and take care! Ask if you have more questions."

        return self.responses['default']
