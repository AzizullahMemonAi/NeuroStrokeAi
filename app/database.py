import sqlite3
import os
import sys
import hashlib
from datetime import datetime

APP_DATA_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), 'CerebralStrokeRiskPrediction')
DB_DIR = os.path.join(APP_DATA_DIR, 'database')
DB_PATH = os.path.join(DB_DIR, 'stroke_app.db')
os.makedirs(DB_DIR, exist_ok=True)

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            age INTEGER,
            gender TEXT,
            hypertension INTEGER,
            heart_disease INTEGER,
            ever_married TEXT,
            work_type TEXT,
            residence_type TEXT,
            avg_glucose_level REAL,
            bmi REAL,
            smoking_status TEXT,
            alcohol_intake TEXT,
            physical_activity TEXT,
            dietary_habits TEXT,
            stress_level REAL,
            bp_systolic REAL,
            bp_diastolic REAL,
            cholesterol_hdl REAL,
            cholesterol_ldl REAL,
            stroke_history INTEGER,
            family_history TEXT,
            symptoms TEXT,
            prediction_result INTEGER,
            prediction_probability REAL,
            risk_level TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_id INTEGER,
            user_id INTEGER,
            actual_outcome INTEGER,
            feedback_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (prediction_id) REFERENCES predictions(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            user_message TEXT,
            bot_response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')



    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(name, email, password, phone):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        hashed = hash_password(password)
        cursor.execute(
            'INSERT INTO users (name, email, password, phone) VALUES (?, ?, ?, ?)',
            (name, email, hashed, phone)
        )
        conn.commit()
        user_id = cursor.lastrowid
        return {'success': True, 'user_id': user_id, 'name': name, 'email': email}
    except sqlite3.IntegrityError:
        return {'success': False, 'error': 'Email already registered!'}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def login_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        hashed = hash_password(password)
        cursor.execute(
            'SELECT * FROM users WHERE email = ? AND password = ?',
            (email, hashed)
        )
        user = cursor.fetchone()
        if user:
            return {'success': True, 'user_id': user['id'], 'name': user['name'], 'email': user['email']}
        return {'success': False, 'error': 'Invalid email or password!'}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def save_prediction(user_id, data, prediction_result, prediction_probability, risk_level):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO predictions (
                user_id, age, gender, hypertension, heart_disease, ever_married,
                work_type, residence_type, avg_glucose_level, bmi, smoking_status,
                alcohol_intake, physical_activity, dietary_habits, stress_level,
                bp_systolic, bp_diastolic, cholesterol_hdl, cholesterol_ldl,
                stroke_history, family_history, symptoms,
                prediction_result, prediction_probability, risk_level
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, data.get('age'), data.get('gender'), data.get('hypertension'),
            data.get('heart_disease'), data.get('ever_married'), data.get('work_type'),
            data.get('residence_type'), data.get('avg_glucose_level'), data.get('bmi'),
            data.get('smoking_status'), data.get('alcohol_intake'),
            data.get('physical_activity'), data.get('dietary_habits'),
            data.get('stress_level'), data.get('bp_systolic'), data.get('bp_diastolic'),
            data.get('cholesterol_hdl'), data.get('cholesterol_ldl'),
            data.get('stroke_history'), data.get('family_history'),
            data.get('symptoms'), prediction_result, prediction_probability, risk_level
        ))
        conn.commit()
        pred_id = cursor.lastrowid
        return {'success': True, 'prediction_id': pred_id}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def get_user_predictions(user_id, limit=20):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'SELECT * FROM predictions WHERE user_id = ? ORDER BY created_at DESC LIMIT ?',
            (user_id, limit)
        )
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def save_feedback(prediction_id, user_id, actual_outcome, feedback_text):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO feedback (prediction_id, user_id, actual_outcome, feedback_text) VALUES (?, ?, ?, ?)',
            (prediction_id, user_id, actual_outcome, feedback_text)
        )
        conn.commit()
        return {'success': True}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def save_chat(user_id, user_message, bot_response):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO chat_history (user_id, user_message, bot_response) VALUES (?, ?, ?)',
            (user_id, user_message, bot_response)
        )
        conn.commit()
    finally:
        conn.close()

def get_all_predictions_for_retraining():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM predictions WHERE prediction_result IS NOT NULL')
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

init_database()
