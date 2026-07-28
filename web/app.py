import sys, os, json, joblib, numpy as np, pandas as pd
from flask import Flask, render_template, request, jsonify, session
import warnings
warnings.filterwarnings('ignore')

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.dirname(__file__))

sys.path.insert(0, BASE_DIR)
from app.database import *
from app.diagnosis_engine import DiagnosisEngine
from app.chatbot import StrokeChatbot

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'cerebral-stroke-risk-prediction-secret-key-2026')

MOD_DIR = os.path.join(BASE_DIR, 'models')
diag_engine = DiagnosisEngine()
chatbot = StrokeChatbot()

model_data = None
label_encoders = {}
scaler = None

def load_model():
    global model_data, label_encoders, scaler
    try:
        mp = os.path.join(MOD_DIR, 'stroke_model.pkl')
        ep = os.path.join(MOD_DIR, 'label_encoders.pkl')
        sp = os.path.join(MOD_DIR, 'scaler.pkl')
        if os.path.exists(mp): model_data = joblib.load(mp)
        if os.path.exists(ep): label_encoders = joblib.load(ep)
        if os.path.exists(sp): scaler = joblib.load(sp)
    except Exception as e:
        print(f"Model load error: {e}")

load_model()



def map_marital(v):
    m = {'Married': 'Yes', 'Single': 'No', 'Divorced': 'No', 'Widowed': 'No'}
    return m.get(v, 'No')

def map_work(v):
    m = {'Private': 'Private', 'Self-employed': 'Self-employed', 'Government Job': 'Govt_job',
         'Never Worked': 'Never_worked', 'Children': 'children'}
    return m.get(v, 'Private')

def map_smoking(v):
    m = {'Non-smoker': 'never smoked', 'Formerly Smoked': 'formerly smoked', 'Currently Smokes': 'smokes'}
    return m.get(v, 'never smoked')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/register', methods=['POST'])
def api_register():
    d = request.json
    r = register_user(d['name'], d['email'], d['password'], d.get('phone', ''))
    return jsonify(r)

@app.route('/api/login', methods=['POST'])
def api_login():
    d = request.json
    r = login_user(d['email'], d['password'])
    if r['success']:
        session['user_id'] = r['user_id']
        session['user_name'] = r['name']
    return jsonify(r)

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/predict', methods=['POST'])
def api_predict():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'})
    try:
        d = request.json
        if not model_data:
            return jsonify({'success': False, 'error': 'Model not loaded'})
        
        age = d['age']; glucose = d['avg_glucose_level']; bmi = d['bmi']; htn = d['hypertension']
        bp_sys = d.get('bp_systolic', 120); stress = d.get('stress_level', 5)
        chol_hdl = d.get('cholesterol_hdl', 50)
        row = {
            'Age': age, 'Gender': d['gender'],
            'Hypertension': htn, 'Heart Disease': d['heart_disease'],
            'Stroke History': d.get('stroke_history', 0),
            'Marital Status': map_marital(d['ever_married']),
            'Work Type': map_work(d['work_type']),
            'Residence Type': d['residence_type'],
            'Average Glucose Level': glucose,
            'Body Mass Index (BMI)': bmi,
            'Smoking Status': map_smoking(d['smoking_status']),
            'Alcohol Intake': d.get('alcohol_intake', 'Never'),
            'Physical Activity': d.get('physical_activity', 'Moderate'),
            'Dietary Habits': d.get('dietary_habits', 'Vegetarian'),
            'Family History of Stroke': d.get('family_history', 'No'),
            'Symptoms': d.get('symptoms', 'None'),
            'BP_Systolic': bp_sys,
            'BP_Diastolic': d.get('bp_diastolic', 80),
            'Cholesterol_HDL': chol_hdl,
            'Cholesterol_LDL': d.get('cholesterol_ldl', 100),
            'Stress Levels': stress,
        }
        row['Age_x_Glucose'] = age * glucose
        row['Age_x_BMI'] = age * bmi
        row['Glucose_x_BMI'] = glucose * bmi
        row['Age_x_Hypertension'] = age * htn
        row['Glucose_x_Hypertension'] = glucose * htn
        row['BMI_x_Hypertension'] = bmi * htn
        row['Age_x_BP_Systolic'] = age * bp_sys
        row['Glucose_x_BP_Systolic'] = glucose * bp_sys
        row['BMI_x_BP_Systolic'] = bmi * bp_sys
        row['Stress_x_BP_Systolic'] = stress * bp_sys
        row['Age_x_Cholesterol_HDL'] = age * chol_hdl
        row['Stress_x_Glucose'] = stress * glucose
        df = pd.DataFrame([row])
        fnames = model_data.get('feature_names', [])
        
        for col in df.select_dtypes(include=['object']).columns:
            if col in label_encoders:
                le = label_encoders[col]
                val = str(df[col].iloc[0])
                df[col] = le.transform([val])[0] if val in le.classes_ else le.transform([le.classes_[0]])[0]
        
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        for f in fnames:
            if f not in df.columns: df[f] = 0
        df = df[fnames]
        
        if scaler is not None:
            cont = model_data.get('cont_scale', [c for c in fnames])
            cont = [c for c in cont if c in df.columns]
            if cont: df[cont] = scaler.transform(df[cont].values)
        
        prob = float(model_data['model'].predict_proba(df.values)[0, 1])
        thresh = model_data.get('threshold', 0.25)
        pred = 1 if prob >= thresh else 0
        
        rf, warns = diag_engine.analyze_risk_factors(d)
        rl = 'Critical' if pred == 1 and prob > 0.6 else ('High' if pred == 1 else ('Moderate' if prob > 0.15 else 'Low'))
        diag = diag_engine.get_detailed_diagnosis(pred, prob, rf, warns)
        diag['severity'] = rl
        guidance = diag_engine.get_lifestyle_guidance(rl)
        if guidance:
            diag['recommendations'] = (diag.get('recommendations', []) + [
                f"Diet: {guidance['diet']}", f"Exercise: {guidance['exercise']}",
                f"Medications: {guidance['medications']}", f"Checkups: {guidance['checkups']}"
            ])[:12]
        
        save_prediction(session['user_id'], d, int(pred), prob, rl)
        
        return jsonify({
            'success': True,
            'prediction': int(pred),
            'probability': prob,
            'risk_level': rl,
            'diagnosis': diag.get('diagnosis', ''),
            'risk_factors': rf,
            'warnings': warns,
            'recommendations': diag.get('recommendations', [])
        })
    except Exception as e:
        import traceback
        return jsonify({'success': False, 'error': str(e), 'trace': traceback.format_exc()})

@app.route('/api/chat', methods=['POST'])
def api_chat():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'})
    msg = request.json.get('message', '')
    resp = chatbot.get_response(msg)
    save_chat(session['user_id'], msg, resp)
    return jsonify({'success': True, 'response': resp})

@app.route('/api/history', methods=['GET'])
def api_history():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'})
    preds = get_user_predictions(session['user_id'])
    return jsonify({'success': True, 'predictions': preds})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)
