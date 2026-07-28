import numpy as np
import pandas as pd
import os
import joblib
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, HistGradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, classification_report, roc_curve)
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
RESOURCES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app', 'resources')
DATASET_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Dataset')
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(RESOURCES_DIR, exist_ok=True)

TARGET_FEATURES = ['Age', 'Gender', 'Hypertension', 'Heart Disease', 'Marital Status',
                   'Work Type', 'Residence Type', 'Average Glucose Level',
                   'Body Mass Index (BMI)', 'Smoking Status']

CONT_SCALE = ['Age', 'Average Glucose Level', 'Body Mass Index (BMI)']
CAT_FEATURES = ['Gender', 'Marital Status', 'Work Type', 'Residence Type', 'Smoking Status']
BINARY_FEATURES = ['Hypertension', 'Heart Disease']

def load_enhanced_data():
    combined_path = os.path.join(DATASET_DIR, 'combined_training_data.csv')
    df = pd.read_csv(combined_path)

    col_map = {
        'age': 'Age', 'gender': 'Gender', 'hypertension': 'Hypertension',
        'heart_disease': 'Heart Disease', 'ever_married': 'Marital Status',
        'work_type': 'Work Type', 'Residence_type': 'Residence Type',
        'avg_glucose_level': 'Average Glucose Level', 'bmi': 'Body Mass Index (BMI)',
        'smoking_status': 'Smoking Status'
    }
    data = {}
    for src, dst in col_map.items():
        if src in df.columns:
            data[dst] = df[src]
    data['target'] = df['stroke'].astype(int)
    result = pd.DataFrame(data)

    for c in BINARY_FEATURES:
        if c in result.columns:
            result[c] = pd.to_numeric(result[c], errors='coerce').fillna(0)

    for c in CONT_SCALE:
        if c in result.columns:
            result[c] = pd.to_numeric(result[c], errors='coerce')

    for c in TARGET_FEATURES:
        if c in result.columns:
            if result[c].dtype in ['float64', 'int64']:
                result[c] = result[c].fillna(result[c].median())
            else:
                result[c] = result[c].fillna('Unknown')

    print(f"   Total: {len(result)}, Stroke rate: {result['target'].mean()*100:.2f}%, Stroke count: {result['target'].sum()}")
    return result

def cap_outliers(df):
    df = df.copy()
    for col in CONT_SCALE:
        if col not in df.columns: continue
        q1 = df[col].quantile(0.001)
        q3 = df[col].quantile(0.999)
        df[col] = df[col].clip(q1, q3)
    return df

def create_interaction_features(df):
    df = df.copy()
    df['Age_x_Glucose'] = df['Age'] * df['Average Glucose Level']
    df['Age_x_BMI'] = df['Age'] * df['Body Mass Index (BMI)']
    df['Glucose_x_BMI'] = df['Average Glucose Level'] * df['Body Mass Index (BMI)']
    df['Age_x_Hypertension'] = df['Age'] * df['Hypertension']
    df['Glucose_x_Hypertension'] = df['Average Glucose Level'] * df['Hypertension']
    df['BMI_x_Hypertension'] = df['Body Mass Index (BMI)'] * df['Hypertension']
    df['Age_sq'] = df['Age'] ** 2
    df['Glucose_sq'] = df['Average Glucose Level'] ** 2
    df['BMI_sq'] = df['Body Mass Index (BMI)'] ** 2
    return df

def encode_and_scale(df):
    df = df.copy()
    le_dict = {}

    for col in CAT_FEATURES:
        if col in df.columns:
            le = LabelEncoder()
            df[col] = df[col].fillna('Unknown').astype(str)
            df[col] = le.fit_transform(df[col])
            le_dict[col] = le

    cont_cols = CONT_SCALE + [c for c in df.columns if c.startswith(('Age_x', 'Glucose_x', 'BMI_x')) or c.endswith('_sq')]
    cont_cols = [c for c in cont_cols if c in df.columns]
    scaler = StandardScaler()
    df[cont_cols] = scaler.fit_transform(df[cont_cols])

    interaction_cols = [c for c in df.columns if c.startswith(('Age_x', 'Glucose_x', 'BMI_x')) or c.endswith('_sq')]
    feature_cols = TARGET_FEATURES + interaction_cols
    feature_cols = [c for c in feature_cols if c in df.columns]
    X = df[feature_cols]
    y = df['target']
    return X, y, le_dict, scaler, feature_cols

def train_ensemble(X_train, y_train, X_test, y_test, feature_names):
    print("\n" + "="*60)
    print("TRAINING OPTIMIZED ENSEMBLE")
    print("="*60)

    print(f"\n[1] Class distribution:")
    print(f"   Train: Stroke={y_train.sum()}, No Stroke={(1-y_train).sum()}, Rate={y_train.mean()*100:.2f}%")
    print(f"   Test:  Stroke={y_test.sum()}, No Stroke={(1-y_test).sum()}, Rate={y_test.mean()*100:.2f}%")

    X_res, y_res = X_train, y_train

    print(f"\n[2] Training models...")

    models_list = []
    weights_list = []

    print("   RandomForest...")
    rf = RandomForestClassifier(
        n_estimators=1000, max_depth=None, min_samples_split=2,
        min_samples_leaf=1, class_weight='balanced',
        random_state=42, n_jobs=-1
    )
    rf.fit(X_res, y_res)
    rp = rf.predict(X_test); rpa = rf.predict_proba(X_test)[:,1]
    ra = accuracy_score(y_test, rp); rf1 = f1_score(y_test, rp); rfa = roc_auc_score(y_test, rpa)
    print(f"   RF:  Acc={ra:.4f}, Prec={precision_score(y_test,rp):.4f}, Rec={recall_score(y_test,rp):.4f}, F1={rf1:.4f}, AUC={rfa:.4f}")
    models_list.append(('rf', rf)); weights_list.append(2)

    print("   XGBoost...")
    xgb = XGBClassifier(
        n_estimators=800, max_depth=7, learning_rate=0.03,
        subsample=0.95, colsample_bytree=0.95,
        reg_alpha=0.1, reg_lambda=0.2,
        gamma=0.1, min_child_weight=3,
        random_state=42, eval_metric='logloss', verbosity=0
    )
    xgb.fit(X_res, y_res)
    xp = xgb.predict(X_test); xpa = xgb.predict_proba(X_test)[:,1]
    xa = accuracy_score(y_test, xp); xf1 = f1_score(y_test, xp); xfa = roc_auc_score(y_test, xpa)
    print(f"   XGB: Acc={xa:.4f}, Prec={precision_score(y_test,xp):.4f}, Rec={recall_score(y_test,xp):.4f}, F1={xf1:.4f}, AUC={xfa:.4f}")
    models_list.append(('xgb', xgb)); weights_list.append(3)

    print("   GradientBoosting...")
    gb = GradientBoostingClassifier(
        n_estimators=600, learning_rate=0.03,
        subsample=0.95, max_depth=4, random_state=42
    )
    gb.fit(X_res, y_res)
    gp = gb.predict(X_test); gpa = gb.predict_proba(X_test)[:,1]
    ga = accuracy_score(y_test, gp); gf1 = f1_score(y_test, gp); gfa = roc_auc_score(y_test, gpa)
    print(f"   GB:  Acc={ga:.4f}, Prec={precision_score(y_test,gp):.4f}, Rec={recall_score(y_test,gp):.4f}, F1={gf1:.4f}, AUC={gfa:.4f}")
    models_list.append(('gb', gb)); weights_list.append(2)

    print("   HistGradientBoosting...")
    hgb = HistGradientBoostingClassifier(
        max_depth=8, learning_rate=0.05, max_iter=400,
        random_state=42
    )
    hgb.fit(X_res, y_res)
    hp = hgb.predict(X_test); hpa = hgb.predict_proba(X_test)[:,1]
    ha = accuracy_score(y_test, hp); hf1 = f1_score(y_test, hp); hfa = roc_auc_score(y_test, hpa)
    print(f"   HGB: Acc={ha:.4f}, Prec={precision_score(y_test,hp):.4f}, Rec={recall_score(y_test,hp):.4f}, F1={hf1:.4f}, AUC={hfa:.4f}")
    models_list.append(('hgb', hgb)); weights_list.append(2)

    print(f"\n[3] Creating ensemble...")
    voting = VotingClassifier(estimators=models_list, voting='soft', weights=weights_list)
    voting.fit(X_res, y_res)

    y_proba = voting.predict_proba(X_test)[:,1]

    print(f"\n[4] Threshold optimization:")
    best_thresh = 0.5
    best_f1 = 0
    best_combined = 0
    print(f"\n   Full threshold scan:")
    for t in np.arange(0.05, 0.76, 0.01):
        tp = (y_proba >= t).astype(int)
        ta = accuracy_score(y_test, tp)
        tp_prec = precision_score(y_test, tp)
        tr = recall_score(y_test, tp)
        tf = f1_score(y_test, tp)
        combined = (ta * 0.5) + (tp_prec * 0.25) + (tr * 0.25)
        if combined > best_combined:
            best_combined = combined
            best_thresh = t
            best_f1 = tf
        if abs(t - round(t * 20) / 20) < 0.001:
            print(f"     {t:.2f}: Acc={ta:.4f}, Prec={tp_prec:.4f}, Rec={tr:.4f}, F1={tf:.4f}")

    y_pred_final = (y_proba >= best_thresh).astype(int)
    acc = accuracy_score(y_test, y_pred_final)
    prec = precision_score(y_test, y_pred_final)
    rec = recall_score(y_test, y_pred_final)
    f1 = f1_score(y_test, y_pred_final)
    auc = roc_auc_score(y_test, y_proba)

    print(f"\n[5] ENSEMBLE RESULTS (best threshold={best_thresh:.2f}, best combined={best_combined:.4f}):")
    print(f"   Accuracy:  {acc:.4f}")
    print(f"   Precision: {prec:.4f}")
    print(f"   Recall:    {rec:.4f}")
    print(f"   F1-Score:  {f1:.4f}")
    print(f"   AUC-ROC:   {auc:.4f}")

    print(f"\n   Classification Report:")
    print(f"{classification_report(y_test, y_pred_final, target_names=['No Stroke','Stroke'])}")

    cm = confusion_matrix(y_test, y_pred_final)
    plt.figure(figsize=(8,6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['No Stroke','Stroke'], yticklabels=['No Stroke','Stroke'])
    plt.title('Confusion Matrix', fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(RESOURCES_DIR, 'confusion_matrix.png'), dpi=150, bbox_inches='tight')
    plt.close()

    fpr, tpr, _ = roc_curve(y_test, y_proba)
    plt.figure(figsize=(8,6))
    plt.plot(fpr, tpr, color='#e74c3c', lw=2, label=f'Ensemble (AUC = {auc:.3f})')
    plt.plot([0,1],[0,1], color='gray', lw=2, linestyle='--', label='Random')
    plt.xlabel('False Positive Rate'); plt.ylabel('True Positive Rate')
    plt.title('ROC Curve', fontweight='bold'); plt.legend(loc='lower right')
    plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig(os.path.join(RESOURCES_DIR, 'roc_curve.png'), dpi=150, bbox_inches='tight')
    plt.close()

    if hasattr(rf, 'feature_importances_'):
        fi = pd.DataFrame({'Feature': feature_names, 'Importance': rf.feature_importances_})
        fi = fi.sort_values('Importance', ascending=False)
        plt.figure(figsize=(10,8))
        sns.barplot(data=fi, y='Feature', x='Importance', palette='RdYlBu_r')
        plt.title('Feature Importance', fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(RESOURCES_DIR, 'feature_importance.png'), dpi=150, bbox_inches='tight')
        plt.close()

    return voting, y_proba, best_thresh

def main():
    print("="*70)
    print("CEREBRAL STROKE RISK PREDICTION - MODEL TRAINING")
    print("="*70)

    print("\n[1] Loading enhanced data...")
    df = load_enhanced_data()

    print("\n[2] Capping outliers...")
    df = cap_outliers(df)

    print("\n[3] Creating interaction features...")
    df = create_interaction_features(df)
    print(f"   Shape: {df.shape}")

    print("\n[4] Encoding & scaling...")
    X, y, le_dict, scaler, feature_names_list = encode_and_scale(df)
    print(f"   X: {X.shape}, Features: {len(feature_names_list)}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"   Train: {X_train.shape}, Test: {X_test.shape}")

    model, y_proba, threshold = train_ensemble(
        X_train, y_train, X_test, y_test, feature_names_list
    )

    print(f"\n[6] Saving model...")
    cont_scale_list = CONT_SCALE.copy()
    cont_scale_list += [c for c in feature_names_list if c.startswith(('Age_x', 'Glucose_x', 'BMI_x')) or c.endswith('_sq')]

    model_data = {
        'model': model,
        'feature_names': feature_names_list,
        'threshold': threshold,
        'scaler': scaler,
        'label_encoders': le_dict,
        'cont_scale': cont_scale_list,
        'binary_features': BINARY_FEATURES,
        'cat_features': CAT_FEATURES
    }
    joblib.dump(model_data, os.path.join(MODELS_DIR, 'stroke_model.pkl'))
    joblib.dump(le_dict, os.path.join(MODELS_DIR, 'label_encoders.pkl'))
    joblib.dump(scaler, os.path.join(MODELS_DIR, 'scaler.pkl'))
    print(f"   Saved to {MODELS_DIR}")

    print("\n" + "="*70)
    print("DONE")
    print("="*70)

if __name__ == '__main__':
    main()
