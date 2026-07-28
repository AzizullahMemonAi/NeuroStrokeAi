import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

RESOURCES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app', 'resources')
os.makedirs(RESOURCES_DIR, exist_ok=True)

FIRST_COL_MAP = {
    'Age': 'age', 'Gender': 'gender', 'Hypertension': 'hypertension',
    'Heart Disease': 'heart_disease', 'Marital Status': 'ever_married',
    'Work Type': 'work_type', 'Residence Type': 'Residence_type',
    'Average Glucose Level': 'avg_glucose_level', 'Body Mass Index (BMI)': 'bmi',
    'Smoking Status': 'smoking_status'
}

SECOND_COL_MAP = {
    'age': 'Age', 'gender': 'Gender', 'hypertension': 'Hypertension',
    'heart_disease': 'Heart Disease', 'ever_married': 'Marital Status',
    'work_type': 'Work Type', 'Residence_type': 'Residence Type',
    'avg_glucose_level': 'Average Glucose Level', 'bmi': 'Body Mass Index (BMI)',
    'smoking_status': 'Smoking Status'
}

def load_and_merge_data():
    df = pd.read_csv(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Dataset', 'merged_unclean_stroke_dataset.csv'), low_memory=False)

    mask_first = df['Age'].notna()
    mask_second = df['stroke'].notna()

    idx_first = df[mask_first].index
    idx_second = df[mask_second].index

    rows = []
    for idx in df.index:
        row = {}
        if idx in idx_first:
            for first_col in FIRST_COL_MAP:
                row[first_col] = df.loc[idx, first_col] if first_col in df.columns else np.nan
            for extra in ['Patient Name', 'Alcohol Intake', 'Physical Activity',
                          'Stroke History', 'Family History of Stroke', 'Dietary Habits',
                          'Stress Levels', 'Blood Pressure Levels', 'Cholesterol Levels',
                          'Symptoms', 'Diagnosis']:
                row[extra] = df.loc[idx, extra] if extra in df.columns else np.nan
            diag = df.loc[idx, 'Diagnosis'] if 'Diagnosis' in df.columns else 'No Stroke'
            row['stroke_target'] = 1.0 if str(diag).strip() == 'Stroke' else 0.0
        elif idx in idx_second:
            for first_col, second_col in FIRST_COL_MAP.items():
                val = df.loc[idx, second_col] if second_col in df.columns else np.nan
                row[first_col] = val
            for extra in ['Patient Name', 'Alcohol Intake', 'Physical Activity',
                          'Stroke History', 'Family History of Stroke', 'Dietary Habits',
                          'Stress Levels', 'Blood Pressure Levels', 'Cholesterol Levels',
                          'Symptoms', 'Diagnosis']:
                row[extra] = np.nan
            row['stroke_target'] = float(df.loc[idx, 'stroke']) if 'stroke' in df.columns else 0.0
        rows.append(row)

    df_merged = pd.DataFrame(rows)
    return df_merged

def clean_data(df):
    df_clean = df.copy()

    df_clean = df_clean.drop(columns=['Patient Name'], errors='ignore')

    df_clean['Gender'] = df_clean['Gender'].fillna('Unknown')

    bp_map = {}
    for val in df_clean['Blood Pressure Levels'].dropna().unique():
        parts = str(val).split('/')
        if len(parts) == 2:
            try:
                systolic = float(parts[0].strip())
                diastolic = float(parts[1].strip())
                bp_map[val] = (systolic, diastolic)
            except:
                continue

    df_clean['BP_Systolic'] = df_clean['Blood Pressure Levels'].map(lambda x: bp_map.get(x, (np.nan, np.nan))[0])
    df_clean['BP_Diastolic'] = df_clean['Blood Pressure Levels'].map(lambda x: bp_map.get(x, (np.nan, np.nan))[1])

    df_clean[['BP_Systolic', 'BP_Diastolic']] = df_clean[['BP_Systolic', 'BP_Diastolic']].fillna(
        df_clean[['BP_Systolic', 'BP_Diastolic']].median()
    )

    chol_map = {}
    for val in df_clean['Cholesterol Levels'].dropna().unique():
        parts = str(val).replace('HDL:', '').replace('LDL:', '').split(',')
        if len(parts) == 2:
            try:
                hdl = float(parts[0].strip())
                ldl = float(parts[1].strip())
                chol_map[val] = (hdl, ldl)
            except:
                continue

    df_clean['Cholesterol_HDL'] = df_clean['Cholesterol Levels'].map(lambda x: chol_map.get(x, (np.nan, np.nan))[0])
    df_clean['Cholesterol_LDL'] = df_clean['Cholesterol Levels'].map(lambda x: chol_map.get(x, (np.nan, np.nan))[1])

    df_clean[['Cholesterol_HDL', 'Cholesterol_LDL']] = df_clean[['Cholesterol_HDL', 'Cholesterol_LDL']].fillna(
        df_clean[['Cholesterol_HDL', 'Cholesterol_LDL']].median()
    )

    df_clean = df_clean.drop(columns=['Blood Pressure Levels', 'Cholesterol Levels'], errors='ignore')

    bool_to_int = ['Hypertension', 'Heart Disease', 'Stroke History']
    for col in bool_to_int:
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)

    for col in ['Age', 'Average Glucose Level', 'Body Mass Index (BMI)', 'Stress Levels']:
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')

    fill_cols = ['Age', 'Average Glucose Level', 'Body Mass Index (BMI)', 'Stress Levels',
                 'BP_Systolic', 'BP_Diastolic', 'Cholesterol_HDL', 'Cholesterol_LDL',
                 'Stroke History', 'Hypertension', 'Heart Disease']
    for col in fill_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].fillna(df_clean[col].median())

    cat_cols = ['Gender', 'Marital Status', 'Work Type', 'Residence Type',
                'Smoking Status', 'Alcohol Intake', 'Physical Activity',
                'Dietary Habits', 'Family History of Stroke', 'Symptoms']
    for col in cat_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].fillna('Unknown')

    df_clean = df_clean.drop(columns=['Diagnosis'], errors='ignore')

    return df_clean

def generate_eda_plots(df):
    sns.set_style("whitegrid")
    plt.rcParams.update({'figure.max_open_warning': 0})

    df['Stroke_Label'] = df['stroke_target'].map({0: 'No Stroke', 1: 'Stroke'})

    fig, axes = plt.subplots(2, 3, figsize=(18, 12))

    sns.histplot(data=df, x='Age', hue='Stroke_Label', bins=40, alpha=0.6, ax=axes[0, 0])
    axes[0, 0].set_title('Age Distribution by Stroke Status', fontsize=14, fontweight='bold')

    crosstab_gender = pd.crosstab(df['Gender'], df['Stroke_Label'])
    if not crosstab_gender.empty:
        crosstab_gender.plot(kind='bar', ax=axes[0, 1], color=['#2ecc71', '#e74c3c'])
        axes[0, 1].set_title('Gender vs Stroke', fontsize=14, fontweight='bold')
        axes[0, 1].legend(title='')
        axes[0, 1].tick_params(axis='x', rotation=0)

    sns.boxplot(data=df, x='Stroke_Label', y='Average Glucose Level', ax=axes[0, 2],
                palette=['#2ecc71', '#e74c3c'])
    axes[0, 2].set_title('Glucose Level vs Stroke', fontsize=14, fontweight='bold')

    sns.boxplot(data=df, x='Stroke_Label', y='Body Mass Index (BMI)', ax=axes[1, 0],
                palette=['#2ecc71', '#e74c3c'])
    axes[1, 0].set_title('BMI vs Stroke', fontsize=14, fontweight='bold')

    crosstab_htn = pd.crosstab(df['Hypertension'], df['Stroke_Label'])
    if not crosstab_htn.empty:
        crosstab_htn.plot(kind='bar', ax=axes[1, 1], color=['#2ecc71', '#e74c3c'])
        axes[1, 1].set_title('Hypertension vs Stroke', fontsize=14, fontweight='bold')
        axes[1, 1].legend(title='')
        axes[1, 1].set_xticklabels(['No HTN', 'HTN'], rotation=0)

    crosstab_hd = pd.crosstab(df['Heart Disease'], df['Stroke_Label'])
    if not crosstab_hd.empty:
        crosstab_hd.plot(kind='bar', ax=axes[1, 2], color=['#2ecc71', '#e74c3c'])
        axes[1, 2].set_title('Heart Disease vs Stroke', fontsize=14, fontweight='bold')
        axes[1, 2].legend(title='')
        axes[1, 2].set_xticklabels(['No HD', 'HD'], rotation=0)

    plt.tight_layout()
    plt.savefig(os.path.join(RESOURCES_DIR, 'eda_main.png'), dpi=150, bbox_inches='tight')
    plt.close()

    fig2, axes2 = plt.subplots(2, 3, figsize=(18, 12))

    cat_plot_configs = [
        ('Smoking Status', 'Smoking Status vs Stroke', axes2[0, 0], 45),
        ('Alcohol Intake', 'Alcohol Intake vs Stroke', axes2[0, 1], 45),
        ('Physical Activity', 'Physical Activity vs Stroke', axes2[0, 2], 45),
        ('Dietary Habits', 'Dietary Habits vs Stroke', axes2[1, 0], 45),
    ]

    for col, title, ax, rot in cat_plot_configs:
        if col in df.columns:
            crosstab = pd.crosstab(df[col], df['Stroke_Label'])
            if not crosstab.empty:
                crosstab.plot(kind='bar', ax=ax, color=['#2ecc71', '#e74c3c'])
                ax.set_title(title, fontsize=14, fontweight='bold')
                ax.legend(title='')
                ax.tick_params(axis='x', rotation=rot)

    if 'Stress Levels' in df.columns:
        sns.boxplot(data=df, x='Stroke_Label', y='Stress Levels', ax=axes2[1, 1],
                    palette=['#2ecc71', '#e74c3c'])
        axes2[1, 1].set_title('Stress Levels vs Stroke', fontsize=14, fontweight='bold')

    crosstab_fam = pd.crosstab(df['Family History of Stroke'], df['Stroke_Label'])
    if not crosstab_fam.empty:
        crosstab_fam.plot(kind='bar', ax=axes2[1, 2], color=['#2ecc71', '#e74c3c'])
        axes2[1, 2].set_title('Family History vs Stroke', fontsize=14, fontweight='bold')
        axes2[1, 2].legend(title='')
        axes2[1, 2].tick_params(axis='x', rotation=0)

    plt.tight_layout()
    plt.savefig(os.path.join(RESOURCES_DIR, 'eda_lifestyle.png'), dpi=150, bbox_inches='tight')
    plt.close()

    fig3, axes3 = plt.subplots(1, 2, figsize=(16, 6))

    if 'BP_Systolic' in df.columns and 'BP_Diastolic' in df.columns:
        df_melt_bp = df.melt(id_vars=['Stroke_Label'],
                             value_vars=['BP_Systolic', 'BP_Diastolic'],
                             var_name='BP Type', value_name='Value')
        sns.boxplot(data=df_melt_bp, x='BP Type', y='Value', hue='Stroke_Label',
                    ax=axes3[0], palette=['#2ecc71', '#e74c3c'])
        axes3[0].set_title('Blood Pressure vs Stroke', fontsize=14, fontweight='bold')

    if 'Cholesterol_HDL' in df.columns and 'Cholesterol_LDL' in df.columns:
        df_chol = df.melt(id_vars=['Stroke_Label'],
                          value_vars=['Cholesterol_HDL', 'Cholesterol_LDL'],
                          var_name='Chol Type', value_name='Value')
        sns.boxplot(data=df_chol, x='Chol Type', y='Value', hue='Stroke_Label',
                    ax=axes3[1], palette=['#2ecc71', '#e74c3c'])
        axes3[1].set_title('Cholesterol vs Stroke', fontsize=14, fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(RESOURCES_DIR, 'eda_clinical.png'), dpi=150, bbox_inches='tight')
    plt.close()

    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    num_cols = [c for c in num_cols if c not in ['stroke_target', 'Stroke_Label']]
    if len(num_cols) > 1:
        plt.figure(figsize=(16, 14))
        corr_matrix = df[num_cols].corr()
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f', cmap='RdBu_r',
                    center=0, square=True, linewidths=0.5, cbar_kws={'shrink': 0.8})
        plt.title('Feature Correlation Heatmap', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(RESOURCES_DIR, 'correlation_heatmap.png'), dpi=150, bbox_inches='tight')
        plt.close()

    target_counts = df['Stroke_Label'].value_counts()
    plt.figure(figsize=(8, 6))
    colors = ['#2ecc71', '#e74c3c']
    plt.pie(target_counts.values, labels=target_counts.index,
            autopct='%1.1f%%', colors=colors, startangle=90,
            explode=(0.05, 0.05))
    plt.title('Stroke Target Distribution', fontsize=14, fontweight='bold')
    plt.savefig(os.path.join(RESOURCES_DIR, 'target_distribution.png'), dpi=150, bbox_inches='tight')
    plt.close()

    return df

def preprocess_for_model(df):
    df_proc = df.copy()
    df_proc = df_proc.drop(columns=['Stroke_Label'], errors='ignore')

    cat_cols = df_proc.select_dtypes(include=['object']).columns.tolist()

    label_encoders = {}
    for col in cat_cols:
        le = LabelEncoder()
        df_proc[col] = df_proc[col].fillna('Unknown').astype(str)
        df_proc[col] = le.fit_transform(df_proc[col])
        label_encoders[col] = le

    num_cols = df_proc.select_dtypes(include=[np.number]).columns.tolist()
    num_cols = [c for c in num_cols if c != 'stroke_target']

    for col in num_cols:
        df_proc[col] = pd.to_numeric(df_proc[col], errors='coerce').fillna(df_proc[col].median())

    scaler = StandardScaler()
    df_proc[num_cols] = scaler.fit_transform(df_proc[num_cols])

    X = df_proc.drop(columns=['stroke_target'])
    y = df_proc['stroke_target']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    return X_train, X_test, y_train, y_test, label_encoders, scaler, X.columns.tolist()

def run_eda():
    print("=" * 70)
    print("CEREBRAL STROKE RISK PREDICTION - EDA & PREPROCESSING")
    print("=" * 70)

    print("\n[1] Loading & Merging Dataset...")
    df = load_and_merge_data()
    print(f"    Raw data shape: {df.shape}")
    print(f"    Columns: {list(df.columns)}")

    stroke_count = df['stroke_target'].sum()
    total = len(df)
    print(f"    Stroke cases: {int(stroke_count)} ({stroke_count/total*100:.2f}%)")
    print(f"    No Stroke: {int(total - stroke_count)} ({(total-stroke_count)/total*100:.2f}%)")

    print("\n[2] Cleaning Data...")
    df_clean = clean_data(df)
    print(f"    Cleaned data shape: {df_clean.shape}")

    missing = df_clean.isnull().sum()
    missing = missing[missing > 0]
    if len(missing) > 0:
        print(f"    Remaining missing values:\n{missing}")
    else:
        print("    No missing values remaining!")

    print("\n[3] Basic Statistics:")
    print(df_clean.describe())

    print(f"\n[4] Target Distribution:")
    print(df_clean['stroke_target'].value_counts())
    print(f"    Stroke rate: {df_clean['stroke_target'].mean()*100:.2f}%")

    print(f"\n[5] Generating EDA Visualizations...")
    os.makedirs(RESOURCES_DIR, exist_ok=True)
    df_clean = generate_eda_plots(df_clean)
    print(f"    Saved to: {RESOURCES_DIR}")

    print(f"\n[6] Preprocessing for ML Model...")
    X_train, X_test, y_train, y_test, encoders, scaler, feature_names = preprocess_for_model(df_clean)
    print(f"    Training set: {X_train.shape}")
    print(f"    Test set: {X_test.shape}")
    print(f"    Features ({len(feature_names)}): {feature_names}")
    print(f"    Training stroke rate: {y_train.mean()*100:.2f}%")
    print(f"    Test stroke rate: {y_test.mean()*100:.2f}%")
    print(f"    Categorical encoders: {list(encoders.keys())}")

    print(f"\n{'='*70}")
    print("EDA & PREPROCESSING COMPLETE")
    print("=" * 70)

    return X_train, X_test, y_train, y_test, encoders, scaler, feature_names, df_clean

if __name__ == '__main__':
    run_eda()
