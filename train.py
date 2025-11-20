
import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# Load data
df = pd.read_excel("dd.xlsx")

# Strip extra spaces from column names
df.columns = df.columns.str.strip()

# Rename columns for consistency
df.rename(columns={
    'Name': 'Full Name',
    'Age': 'Age',
    'Weight(in Kg)': 'Weight (kg)',
    'Height (in feet)': 'Height (feet)',
    'Goal in Fitness': 'Fitness Goal',
    'Food Style': 'Food Preference',
    'Any Health Issues': 'Health Issues',
    'Workout Plans': 'Workout Plan',
    'Diet Plan': 'Diet Plan'
}, inplace=True)

# Drop unnecessary columns
df.drop(columns=['Timestamp', 'Photo', 'Contact Number', 'Full Name'], inplace=True, errors='ignore')

# Convert numeric columns
df['Weight (kg)'] = pd.to_numeric(df['Weight (kg)'], errors='coerce')
df['Height (feet)'] = pd.to_numeric(df['Height (feet)'], errors='coerce')
df['Age'] = pd.to_numeric(df['Age'], errors='coerce')

# Drop rows with missing essential data
df.dropna(subset=['Age', 'Weight (kg)', 'Height (feet)', 'Fitness Goal', 'Food Preference', 'Health Issues', 'Workout Plan', 'Diet Plan'], inplace=True)

# Calculate BMI
df['BMI'] = df['Weight (kg)'] / ((df['Height (feet)'] * 0.3048) ** 2)

# Encode categorical features
categorical_cols = ['Fitness Goal', 'Food Preference', 'Health Issues', 'Workout Plan', 'Diet Plan']
label_encoders = {}

for col in categorical_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    label_encoders[col] = le

# Save encoders
joblib.dump(label_encoders, "label_encoders.pkl")

# Prepare features and labels
features = ['Age', 'Weight (kg)', 'Height (feet)', 'BMI', 'Fitness Goal', 'Food Preference', 'Health Issues']
X = df[features]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Save scaler
joblib.dump(scaler, "scaler.pkl")

# TRAINING WORKOUT PLAN MODEL
y_workout = df['Workout Plan']
X_train_w, X_test_w, y_train_w, y_test_w = train_test_split(X_scaled, y_workout, test_size=0.2, random_state=42)

workout_model = RandomForestClassifier()
workout_model.fit(X_train_w, y_train_w)
y_pred_w = workout_model.predict(X_test_w)
print("Workout Plan Model Report:\n", classification_report(y_test_w, y_pred_w))

joblib.dump(workout_model, "workout_model.pkl")

# TRAINING DIET PLAN MODEL
y_diet = df['Diet Plan']
X_train_d, X_test_d, y_train_d, y_test_d = train_test_split(X_scaled, y_diet, test_size=0.2, random_state=42)

diet_model = RandomForestClassifier()
diet_model.fit(X_train_d, y_train_d)
y_pred_d = diet_model.predict(X_test_d)
print("Diet Plan Model Report:\n", classification_report(y_test_d, y_pred_d))

joblib.dump(diet_model, "diet_model.pkl")
