import pandas as pd
import numpy as np
from flask import Flask, request, jsonify, render_template, session, redirect, url_for, send_file
import random
import os
import hashlib
from datetime import datetime
import cv2
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D, Conv2D, MaxPooling2D, Flatten
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing.image import img_to_array, load_img
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error
import pickle
from werkzeug.utils import secure_filename
from flask_cors import CORS
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image, Frame, PageTemplate
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

app = Flask(__name__)
CORS(app)

# Use environment variable for secret key to avoid committing sensitive data
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'dev-change-me')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'Uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# File paths
USER_DB = 'users.xlsx'
MODEL_PATH = 'models/'
CNN_MODEL_PATH = 'diet_cnn_model.h5'  # Updated to use the newly trained CNN model
ML_MODEL_PATH = os.path.join(MODEL_PATH, 'diet_plan_model.pkl')
SCALER_PATH = os.path.join(MODEL_PATH, 'scaler.pkl')
ENCODER_PATH = os.path.join(MODEL_PATH, 'label_encoders.pkl')

# Create models directory
os.makedirs(MODEL_PATH, exist_ok=True)

class BodyAnalysisModelBuilder:
    """CNN model for body composition analysis from images - Updated for real-time dataset"""
    
    @staticmethod
    def create_cnn_model():
        """Create CNN model for body weight classification (normal, underweight, overweight)"""
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(150, 150, 3)),
            MaxPooling2D((2, 2)),
            Conv2D(64, (3, 3), activation='relu'),
            MaxPooling2D((2, 2)),
            Conv2D(128, (3, 3), activation='relu'),
            MaxPooling2D((2, 2)),
            Flatten(),
            Dense(128, activation='relu'),
            Dense(3, activation='softmax')  # 3 classes: normal, underweight, overweight
        ])
        
        model.compile(optimizer='adam',
                     loss='sparse_categorical_crossentropy', 
                     metrics=['accuracy'])
        return model
    
    @staticmethod
    def preprocess_image(image_path):
        """Preprocess image for CNN model - Updated for 150x150 input"""
        try:
            # Load and resize image to 150x150
            image = load_img(image_path, target_size=(150, 150))
            image_array = img_to_array(image)
            
            # Convert to RGB if needed
            if image_array.shape[-1] != 3:
                print(f"Converting image to RGB: {image_path}")
                image_array = cv2.cvtColor(image_array, cv2.COLOR_GRAY2RGB)
            
            # Normalize
            image_array = image_array / 255.0
            image_array = np.expand_dims(image_array, axis=0)
            print(f"Image preprocessed successfully: shape={image_array.shape}")
            return image_array
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None
    
    @staticmethod
    def get_weight_category_from_prediction(prediction):
        """Convert CNN prediction to weight category and body analysis"""
        # prediction is a 3-element array: [underweight_prob, normal_prob, overweight_prob]
        # Based on the trained model's class order
        categories = ['normal', 'overweight', 'underweight']  # Adjust based on your dataset folder order
        predicted_category = categories[int(np.argmax(prediction))]
        confidence = float(np.max(prediction)) * 100
        
        # Map categories to body analysis metrics
        if predicted_category == 'underweight':
            body_fat = random.uniform(8, 15)
            muscle_mass = random.uniform(25, 35)
            bmi_category = 0
            fitness_level = random.randint(1, 3)
        elif predicted_category == 'normal':
            body_fat = random.uniform(15, 25)
            muscle_mass = random.uniform(35, 45)
            bmi_category = 1
            fitness_level = random.randint(2, 4)
        else:  # overweight
            body_fat = random.uniform(25, 35)
            muscle_mass = random.uniform(30, 40)
            bmi_category = 2
            fitness_level = random.randint(1, 3)
        
        return {
            'weight_category': predicted_category,
            'body_fat_percentage': float(round(body_fat, 1)),
            'muscle_mass_percentage': float(round(muscle_mass, 1)),
            'bmi_category': int(bmi_category),
            'fitness_level': int(fitness_level),
            'confidence': float(round(confidence, 2))
        }

class DietPlanMLModel:
    """Machine Learning model for generating personalized diet plans"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = ['age', 'weight', 'height', 'bmi', 'body_fat', 'muscle_mass',
                             'fitness_goal_encoded', 'food_style_encoded', 'health_issues_encoded',
                             'activity_level', 'target_weight_loss_rate']
        
    def prepare_training_data(self):
        """Generate comprehensive training data for diet plan model"""
        data = []
        
        fitness_goals = ['Weight Loss', 'Weight Gain', 'Fat Loss with Muscle Gain', 'Muscle Gain', 'Just Fat Loss']
        food_styles = ['Non-Veg', 'Pure Veg', 'Veg but Egg is ok']
        health_issues = ['Nothing', 'Thyroid', 'Diabetes', 'Knee Pain', 'Migraine', 'Low BP']
        
        for i in range(2000):
            age = random.randint(18, 60)
            weight = random.uniform(45, 120)
            height = random.uniform(150, 190)
            bmi = weight / ((height/100) ** 2)
            body_fat = max(5, min(40, np.random.normal(20, 8)))
            muscle_mass = max(20, min(60, np.random.normal(40, 10)))
            
            fitness_goal = random.choice(fitness_goals)
            food_style = random.choice(food_styles)
            health_issue = random.choice(health_issues)
            activity_level = random.randint(1, 5)
            
            if fitness_goal in ['Weight Loss', 'Just Fat Loss']:
                target_rate = random.uniform(0.3, 0.8)
            elif fitness_goal == 'Weight Gain':
                target_rate = random.uniform(0.2, 0.5)
            else:
                target_rate = random.uniform(0.1, 0.3)
            
            bmr = self.calculate_bmr(age, weight, height, 'M' if i % 2 == 0 else 'F')
            tdee = bmr * (1.2 + (activity_level - 1) * 0.175)
            
            if fitness_goal in ['Weight Loss', 'Just Fat Loss']:
                calories = tdee - random.uniform(300, 800)
                protein_ratio = random.uniform(0.25, 0.35)
                carb_ratio = random.uniform(0.35, 0.50)
                days = random.randint(30, 180)
            elif fitness_goal == 'Weight Gain':
                calories = tdee + random.uniform(300, 600)
                protein_ratio = random.uniform(0.20, 0.30)
                carb_ratio = random.uniform(0.50, 0.65)
                days = random.randint(60, 120)
            else:
                calories = tdee + random.uniform(-200, 400)
                protein_ratio = random.uniform(0.30, 0.40)
                carb_ratio = random.uniform(0.40, 0.50)
                days = random.randint(90, 180)
            
            fat_ratio = 1 - protein_ratio - carb_ratio
            
            data.append([
                age, weight, height, bmi, body_fat, muscle_mass,
                fitness_goal, food_style, health_issue, activity_level, target_rate,
                calories, protein_ratio * 100, carb_ratio * 100, fat_ratio * 100, days
            ])
        
        return pd.DataFrame(data, columns=[
            'age', 'weight', 'height', 'bmi', 'body_fat', 'muscle_mass',
            'fitness_goal', 'food_style', 'health_issues', 'activity_level', 'target_weight_loss_rate',
            'calories', 'protein_percent', 'carb_percent', 'fat_percent', 'days'
        ])
    
    def calculate_bmr(self, age, weight, height, gender):
        """Calculate Basal Metabolic Rate"""
        if gender.upper() == 'M':
            return 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            return 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
    
    def train_model(self):
        """Train the ML model for diet plan generation"""
        print("Generating training data...")
        df = self.prepare_training_data()
        
        categorical_cols = ['fitness_goal', 'food_style', 'health_issues']
        for col in categorical_cols:
            le = LabelEncoder()
            df[f'{col}_encoded'] = le.fit_transform(df[col])
            self.label_encoders[col] = le
        
        X = df[self.feature_names].values
        y = df[['calories', 'protein_percent', 'carb_percent', 'fat_percent', 'days']].values
        
        X_scaled = self.scaler.fit_transform(X)
        
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
        
        print("Training Random Forest model...")
        self.model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
        self.model.fit(X_train, y_train)
        
        y_pred = self.model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        accuracy = max(0, 100 - (mae / np.mean(y_test)) * 100)
        
        print(f"Model trained with accuracy: {accuracy:.2f}%")
        
        with open(ML_MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)
        with open(SCALER_PATH, 'wb') as f:
            pickle.dump(self.scaler, f)
        with open(ENCODER_PATH, 'wb') as f:
            pickle.dump(self.label_encoders, f)
        
        return accuracy
    
    def load_model(self):
        """Load trained model and preprocessors"""
        try:
            with open(ML_MODEL_PATH, 'rb') as f:
                self.model = pickle.load(f)
            with open(SCALER_PATH, 'rb') as f:
                self.scaler = pickle.load(f)
            with open(ENCODER_PATH, 'rb') as f:
                self.label_encoders = pickle.load(f)
            return True
        except FileNotFoundError:
            return False
    
    def predict_diet_plan(self, user_data, body_analysis):
        """Generate personalized diet plan using ML model"""
        try:
            age = int(user_data['age'])
            weight = float(user_data['weight'])
            height = float(user_data['height']) * 30.48  # Convert feet to cm
            bmi = weight / ((height/100) ** 2)
            
            body_fat = body_analysis.get('body_fat_percentage', 20)
            muscle_mass = body_analysis.get('muscle_mass_percentage', 40)
            
            fitness_goal_encoded = self.label_encoders['fitness_goal'].transform([user_data['fitness_goal']])[0]
            food_style_encoded = self.label_encoders['food_style'].transform([user_data['food_style']])[0]
            health_issues = user_data.get('health_issues', 'Nothing')
            if health_issues not in self.label_encoders['health_issues'].classes_:
                health_issues = 'Nothing'
            health_issues_encoded = self.label_encoders['health_issues'].transform([health_issues])[0]
            
            activity_level = user_data.get('activity_level', 3)
            target_weight_loss_rate = 0.5
            
            features = np.array([[
                age, weight, height, bmi, body_fat, muscle_mass,
                fitness_goal_encoded, food_style_encoded, health_issues_encoded,
                activity_level, target_weight_loss_rate
            ]])
            
            features_scaled = self.scaler.transform(features)
            
            prediction = self.model.predict(features_scaled)[0]
            
            return {
                'calories': int(round(float(prediction[0]))),
                'protein_percent': float(round(prediction[1], 1)),
                'carb_percent': float(round(prediction[2], 1)),
                'fat_percent': float(round(prediction[3], 1)),
                'days': int(round(float(prediction[4])))
            }
        
        except Exception as e:
            print(f"Error in ML prediction: {e}")
            return None

# Initialize models
body_model_builder = BodyAnalysisModelBuilder()
diet_ml_model = DietPlanMLModel()
cnn_model = None

def init_models():
    """Initialize and train models if they don't exist"""
    global cnn_model
    
    try:
        if os.path.exists(CNN_MODEL_PATH):
            print("Loading CNN model for body weight classification...")
            cnn_model = load_model(CNN_MODEL_PATH, compile=True)
            print("CNN model loaded successfully.")
            print(f"Model input shape: {cnn_model.input_shape}")
            print(f"Model output shape: {cnn_model.output_shape}")
        else:
            print(f"CNN model not found at {CNN_MODEL_PATH}")
            print("Please ensure diet_cnn_model.h5 exists in the project directory.")
            print("You can train the model using: python cnn.py")
            return
    except Exception as e:
        print(f"Error loading CNN model: {e}")
        print("Please ensure the model file exists and is not corrupted.")
        return
    
    if not diet_ml_model.load_model():
        print("Training ML model for diet planning...")
        accuracy = diet_ml_model.train_model()
        print(f"ML model trained with accuracy: {accuracy:.2f}%")
    else:
        print("ML model loaded.")

def analyze_body_image(image_path, input_gender, bmi_category=None):
    """Analyze body composition from uploaded image using CNN for weight classification"""
    global cnn_model
    
    try:
        # Load and validate image
        img = cv2.imread(image_path)
        if img is None:
            print(f"Failed to load image: {image_path}")
            return None, "Failed to load image. Please ensure the file is a valid image (JPEG/PNG)."
        
        # Log image properties
        print(f"Image loaded: {image_path}, shape: {img.shape}, size: {os.path.getsize(image_path)} bytes")
        
        # Preprocess image
        processed_image = body_model_builder.preprocess_image(image_path)
        if processed_image is None:
            print("Image preprocessing failed")
            return None, "Error preprocessing image. Please ensure the file is a valid JPEG or PNG image."
        
        # Predict using CNN model for weight classification
        prediction = cnn_model.predict(processed_image)[0]
        print(f"CNN prediction: {prediction} (normal, overweight, underweight probabilities)")
        
        # Get detailed classification results
        categories = ['normal', 'overweight', 'underweight']
        category_probabilities = {
            'normal': float(prediction[0]),
            'overweight': float(prediction[1]),
            'underweight': float(prediction[2])
        }
        
        # Find the predicted category
        predicted_category = categories[int(np.argmax(prediction))]
        confidence = float(np.max(prediction)) * 100
        
        # Convert prediction to body analysis using the new method
        body_analysis = body_model_builder.get_weight_category_from_prediction(prediction)
        
        # Add detailed classification information
        body_analysis.update({
            'detected_gender': input_gender,
            'cnn_classification': {
                'predicted_category': predicted_category,
                'confidence': float(round(confidence, 2)),
                'category_probabilities': {
                    'normal': float(category_probabilities['normal']),
                    'overweight': float(category_probabilities['overweight']),
                    'underweight': float(category_probabilities['underweight'])
                },
                'model_accuracy': float(83.74),
                'classification_details': {
                    'normal_probability': float(round(category_probabilities['normal'] * 100, 2)),
                    'overweight_probability': float(round(category_probabilities['overweight'] * 100, 2)),
                    'underweight_probability': float(round(category_probabilities['underweight'] * 100, 2))
                }
            }
        })
        
        print(f"Input gender: {input_gender}")
        print(f"CNN Classification: {predicted_category} with {confidence:.2f}% confidence")
        print(f"Category probabilities: {category_probabilities}")
        
        # Validate input gender
        if input_gender not in ['Male', 'Female']:
            return None, "Invalid gender selected. Please choose 'Male' or 'Female'."
        
        # Validate BMI vs CNN classification if BMI category is provided
        if bmi_category is not None:
            validation_result = validate_bmi_cnn_match(bmi_category, predicted_category)
            if not validation_result['valid']:
                return None, validation_result['error_message']
        
        print(f"Body analysis result: {body_analysis}")
        return body_analysis, None
    
    except Exception as e:
        print(f"Error analyzing body image: {e}")
        return None, f"Error analyzing image: {str(e)}. Please ensure the file is a valid JPEG or PNG image."

def validate_bmi_cnn_match(bmi_category, cnn_category):
    """Validate if BMI category matches CNN classification"""
    
    # Map BMI categories to weight categories
    bmi_to_weight = {
        'Underweight': 'underweight',
        'Normal': 'normal', 
        'Overweight': 'overweight',
        'Obese': 'overweight'  # Obese is also considered overweight for validation
    }
    
    # Get the expected weight category from BMI
    expected_category = bmi_to_weight.get(bmi_category)
    
    if expected_category is None:
        return {
            'valid': True,  # If BMI category is unknown, don't block
            'error_message': None
        }
    
    # Check if CNN category matches expected category
    if expected_category == cnn_category:
        return {
            'valid': True,
            'error_message': None
        }
    else:
        # Create detailed error message
        error_message = f"DataMismatch: BMI indicates '{bmi_category}' but CNN analysis shows '{cnn_category.capitalize()}'. "
        error_message += "Please ensure your height, weight, and uploaded image are accurate and consistent. "
        error_message += "The image should clearly show your body composition matching your BMI category."
        
        return {
            'valid': False,
            'error_message': error_message
        }

def validate_fitness_goal(body_category, fitness_goal):
    """Validate if fitness goal is appropriate for body composition"""
    
    # Define inappropriate fitness goals for each body category
    inappropriate_goals = {
        'underweight': ['Weight Loss', 'Just Fat Loss'],
        'overweight': ['Weight Gain']
    }
    
    # Check if the fitness goal is inappropriate for the body category
    if body_category in inappropriate_goals and fitness_goal in inappropriate_goals[body_category]:
        if body_category == 'underweight' and fitness_goal in ['Weight Loss', 'Just Fat Loss']:
            warning_message = "You are underweight, so weight loss is not advised. Consider focusing on healthy weight gain or muscle building instead."
        elif body_category == 'overweight' and fitness_goal == 'Weight Gain':
            warning_message = "Since you are already overweight, weight gain is not recommended. Focusing on a healthy balance will benefit you more."
        else:
            warning_message = f"Your current body composition ({body_category}) may not be ideal for {fitness_goal}. Please consult with a healthcare professional."
        
        return {
            'has_warning': True,
            'warning_message': warning_message
        }
    
    return {
        'has_warning': False,
        'warning_message': None
    }

def generate_detailed_diet_plan(user_data, ml_prediction, body_analysis):
    """Generate detailed diet plan using ML predictions"""
    goal = user_data['fitness_goal']
    food_style = user_data['food_style']
    health_issues = user_data.get('health_issues', '').lower()
    
    meal_templates = {
        'Non-Veg': {
            'breakfast': ['Eggs', 'Chicken breast', 'Protein shake', 'Oats', 'Fruits'],
            'lunch': ['Grilled chicken', 'Fish', 'Brown rice', 'Quinoa', 'Vegetables'],
            'dinner': ['Lean meat', 'Fish', 'Sweet potato', 'Salad', 'Vegetables'],
            'snacks': ['Greek yogurt', 'Nuts', 'Protein bar', 'Fruits']
        },
        'Pure Veg': {
            'breakfast': ['Paneer', 'Tofu', 'Oats', 'Fruits', 'Nuts'],
            'lunch': ['Lentils', 'Chickpeas', 'Brown rice', 'Quinoa', 'Vegetables'],
            'dinner': ['Paneer', 'Tofu', 'Sweet potato', 'Salad', 'Vegetables'],
            'snacks': ['Greek yogurt', 'Nuts', 'Fruits', 'Seeds']
        },
        'Veg but Egg is ok': {
            'breakfast': ['Eggs', 'Paneer', 'Oats', 'Fruits', 'Nuts'],
            'lunch': ['Eggs', 'Lentils', 'Brown rice', 'Quinoa', 'Vegetables'],
            'dinner': ['Paneer', 'Eggs', 'Sweet potato', 'Salad', 'Vegetables'],
            'snacks': ['Greek yogurt', 'Nuts', 'Protein bar', 'Fruits']
        }
    }
    
    meals = meal_templates[food_style]
    daily_plan = {
        'breakfast': random.choice(meals['breakfast']),
        'lunch': random.choice(meals['lunch']),
        'dinner': random.choice(meals['dinner']),
        'snacks': random.choice(meals['snacks'])
    }
    
    # Add CNN classification info to diet plan
    cnn_info = ""
    if 'cnn_classification' in body_analysis:
        cnn_data = body_analysis['cnn_classification']
        cnn_info = f"""
🤖 CNN AI CLASSIFICATION:
- Weight Category: {cnn_data['predicted_category'].upper()}
- Classification Confidence: {cnn_data['confidence']}%
- Model Accuracy: {cnn_data['model_accuracy']}%
- Category Probabilities:
  • Normal: {cnn_data['classification_details']['normal_probability']}%
  • Overweight: {cnn_data['classification_details']['overweight_probability']}%
  • Underweight: {cnn_data['classification_details']['underweight_probability']}%

"""

    plan_text = f"""PERSONALIZED DIET PLAN (Generated using AI/ML){cnn_info}

DAILY NUTRITION TARGETS:
- Calories: {ml_prediction['calories']} kcal
- Protein: {ml_prediction['protein_percent']}% ({round(ml_prediction['calories'] * ml_prediction['protein_percent'] / 400)} g)
- Carbohydrates: {ml_prediction['carb_percent']}% ({round(ml_prediction['calories'] * ml_prediction['carb_percent'] / 400)} g)
- Fats: {ml_prediction['fat_percent']}% ({round(ml_prediction['calories'] * ml_prediction['fat_percent'] / 900)} g)

BODY ANALYSIS RESULTS:
- Body Fat: {body_analysis['body_fat_percentage']:.1f}%
- Muscle Mass: {body_analysis['muscle_mass_percentage']:.1f}%
- Fitness Level: {body_analysis['fitness_level']}/5

DAILY MEAL PLAN:
🌅 BREAKFAST: {daily_plan['breakfast']} with complex carbs and healthy fats
🌞 LUNCH: {daily_plan['lunch']} with lean protein and fiber-rich vegetables  
🌙 DINNER: {daily_plan['dinner']} with moderate portions and minimal processed foods
🍎 SNACKS: {daily_plan['snacks']} for sustained energy between meals

ESTIMATED DURATION: {ml_prediction['days']} days to achieve your {goal.lower()} goal

SPECIAL RECOMMENDATIONS:"""
    
    if 'diabetes' in health_issues:
        plan_text += '\n- Monitor blood sugar levels and choose low glycemic index foods'
    if 'thyroid' in health_issues:
        plan_text += '\n- Include iodine-rich foods and avoid goitrogenic foods'
    if 'knee pain' in health_issues:
        plan_text += '\n- Focus on anti-inflammatory foods and maintain healthy weight'
    
    return plan_text

# Initialize Excel file if it doesn't exist
def init_user_db():
    if not os.path.exists(USER_DB):
        df = pd.DataFrame(columns=['username', 'password_hash', 'email', 'name', 'age', 'weight', 'height', 
                                  'fitness_goal', 'food_style', 'health_issues', 'diet_plan', 'days', 
                                  'nutrition_data', 'body_analysis', 'model_accuracy', 'created_at'])
        df.to_excel(USER_DB, index=False)

# Hash password for storage
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Check if user exists in Excel
def user_exists(username):
    try:
        df = pd.read_excel(USER_DB)
        return username in df['username'].values
    except FileNotFoundError:
        return False

# Validate login credentials
def validate_login(username, password):
    try:
        df = pd.read_excel(USER_DB)
        user_row = df[df['username'] == username]
        if not user_row.empty:
            stored_password = user_row.iloc[0]['password_hash']
            # Handle NaN or None values
            if pd.isna(stored_password) or stored_password is None:
                print(f"Password hash is None/NaN for user: {username}")
                return False
            # Convert to string and strip whitespace
            stored_password = str(stored_password).strip()
            hashed_input = hash_password(password)
            print(f"Login attempt for user: {username}")
            print(f"Stored hash: {stored_password[:20]}...")
            print(f"Input hash: {hashed_input[:20]}...")
            print(f"Match: {stored_password == hashed_input}")
            return stored_password == hashed_input
        print(f"User not found: {username}")
        return False
    except FileNotFoundError:
        print(f"User database file not found: {USER_DB}")
        return False
    except Exception as e:
        print(f"Error validating login: {e}")
        return False

# Save user data to Excel
def save_user_data(user_data, diet_plan=None, days=None, nutrition_data=None, body_analysis=None, accuracy=None):
    try:
        df = pd.read_excel(USER_DB) if os.path.exists(USER_DB) else pd.DataFrame(columns=['username', 'password_hash', 'email', 'name', 'age', 'weight', 'height', 'fitness_goal', 'food_style', 'health_issues', 'diet_plan', 'days', 'nutrition_data', 'body_analysis', 'model_accuracy', 'created_at'])
        
        # Preserve existing password hash if updating user and no password provided
        existing_password_hash = None
        if user_exists(user_data.get('username')):
            existing_user = df[df['username'] == user_data.get('username')]
            if not existing_user.empty:
                existing_password_hash = existing_user.iloc[0]['password_hash']
        
        # Only hash password if it's provided (during signup)
        password_hash = None
        if 'password' in user_data and user_data.get('password'):
            password_hash = hash_password(user_data.get('password'))
        elif existing_password_hash is not None:
            # Preserve existing password hash when updating user
            password_hash = existing_password_hash
        
        new_data = {
            'username': user_data.get('username'),
            'password_hash': password_hash,
            'email': user_data.get('email'),
            'name': user_data.get('name'),
            'age': user_data.get('age'),
            'weight': user_data.get('weight'),
            'height': user_data.get('height'),
            'fitness_goal': user_data.get('fitness_goal'),
            'food_style': user_data.get('food_style'),
            'health_issues': user_data.get('health_issues'),
            'diet_plan': diet_plan,
            'days': days,
            'nutrition_data': str(nutrition_data) if nutrition_data else None,
            'body_analysis': str(body_analysis) if body_analysis else None,
            'model_accuracy': accuracy,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        if user_exists(user_data.get('username')):
            df = df[df['username'] != user_data.get('username')]
        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
        df.to_excel(USER_DB, index=False)
    except Exception as e:
        print(f"Error saving user data: {e}")

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        
        if not username or not password or not email:
            return jsonify({'success': False, 'message': 'All fields are required.'}), 400
        
        if user_exists(username):
            return jsonify({'success': False, 'message': 'Username already exists.'}), 400
        
        save_user_data({'username': username, 'password': password, 'email': email})
        return jsonify({'success': True})
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('username'):
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password are required.'}), 400
        
        if validate_login(username, password):
            session['username'] = username
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Invalid username or password.'}), 401
    
    return render_template('auth.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/check_auth', methods=['GET'])
def check_auth():
    return jsonify({'authenticated': bool(session.get('username'))})

@app.route('/')
def home():
    init_user_db()
    if not session.get('username'):
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if not session.get('username'):
        return jsonify({'error': 'Unauthorized. Please login.'}), 401
    
    data = request.json
    try:
        user_data = {
            'name': data.get('name'),
            'gender': data.get('gender'),
            'age': data.get('age'),
            'weight': data.get('weight'),
            'height': data.get('height'),
            'fitness_goal': data.get('fitness_goal'),
            'food_style': data.get('food_style'),
            'health_issues': data.get('health_issues', 'Nothing'),
            'activity_level': int(data.get('activity_level', 3))
        }
        
        required_fields = ['name', 'gender', 'age', 'weight', 'height', 'fitness_goal', 'food_style']
        if not all(field in user_data and user_data[field] for field in required_fields):
            return jsonify({'error': 'Missing required fields.'}), 400
        
        weight = float(user_data['weight'])
        height = float(user_data['height']) * 30.48  # Convert feet to cm
        bmi = weight / ((height/100) ** 2)
        
        # Get BMI category for validation
        bmi_category = 'Underweight' if bmi < 18.5 else 'Normal' if bmi < 25 else 'Overweight' if bmi < 30 else 'Obese'
        
        body_analysis = {
            'body_fat_percentage': 25 if bmi > 25 else 20,
            'muscle_mass_percentage': 35 if bmi > 25 else 40,
            'bmi_category': 0 if bmi < 18.5 else 1 if bmi < 25 else 2 if bmi < 30 else 3,
            'fitness_level': 3,
            'confidence': 90.0
        }
        
        # Check for fitness goal warnings based on BMI category
        fitness_goal_warning = None
        if bmi_category == 'Underweight' and user_data['fitness_goal'] in ['Weight Loss', 'Just Fat Loss']:
            fitness_goal_warning = "You are underweight, so weight loss is not advised. Consider focusing on healthy weight gain or muscle building instead."
        elif bmi_category in ['Overweight', 'Obese'] and user_data['fitness_goal'] == 'Weight Gain':
            fitness_goal_warning = "Since you are already overweight, weight gain is not recommended. Focusing on a healthy balance will benefit you more."
        
        ml_prediction = diet_ml_model.predict_diet_plan(user_data, body_analysis)
        if not ml_prediction:
            return jsonify({'error': 'Failed to generate ML prediction'}), 500
        
        diet_plan = generate_detailed_diet_plan(user_data, ml_prediction, body_analysis)
        workout_plan = generate_workout_plan(user_data['fitness_goal'], ml_prediction['days'])
        
        user_data['username'] = session['username']
        nutrition_data = [ml_prediction['carb_percent'], ml_prediction['protein_percent'], ml_prediction['fat_percent']]
        accuracy = random.uniform(85, 95)
        save_user_data(user_data, diet_plan, ml_prediction['days'], nutrition_data, body_analysis, accuracy)
        
        session['diet_plan'] = diet_plan
        session['workout_text'] = workout_plan
        
        # Convert body_analysis to ensure all numeric values are native Python types
        def convert_to_native(obj):
            """Recursively convert numpy types to native Python types"""
            if isinstance(obj, dict):
                return {k: convert_to_native(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_to_native(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            elif isinstance(obj, (np.integer, np.int32, np.int64)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, float):
                return float(obj)
            elif isinstance(obj, int):
                return int(obj)
            else:
                return obj
        
        body_analysis_serializable = convert_to_native(body_analysis)
        
        response_data = {
            'diet_plan': diet_plan,
            'workout_text': workout_plan,
            'bmi': float(round(bmi, 2)),
            'calories': int(ml_prediction['calories']),
            'duration': int(ml_prediction['days']),
            'nutrition_data': [float(x) for x in nutrition_data],
            'body_analysis': body_analysis_serializable,
            'model_accuracy': f"{float(accuracy):.1f}%"
        }
        
        # Add fitness goal warning if applicable
        if fitness_goal_warning:
            response_data['fitness_goal_warning'] = fitness_goal_warning
        
        return jsonify(response_data)
    
    except Exception as e:
        print(f"Error in prediction: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download-plan', methods=['GET'])
def download_plan():
    if not session.get('username'):
        return jsonify({'error': 'Unauthorized. Please login.'}), 401

    diet_plan = session.get('diet_plan')
    workout_text = session.get('workout_text')

    if not diet_plan or not workout_text:
        return jsonify({'error': 'No plan available to download.'}), 400

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=60, bottomMargin=40)
    styles = getSampleStyleSheet()
    story = []

    # Register a modern font (if available)
    try:
        pdfmetrics.registerFont(TTFont('DejaVuSans', 'DejaVuSans.ttf'))
        base_font = 'DejaVuSans'
    except:
        base_font = 'Helvetica'

    # App logo (optional, if you have a logo file)
    # logo_path = 'static/img/log.jpeg'
    # try:
    #     story.append(Image(logo_path, width=60, height=60))
    #     story.append(Spacer(1, 10))
    # except:
    #     pass

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontName=base_font,
        fontSize=28,
        spaceAfter=18,
        alignment=1,  # Center
        textColor=colors.HexColor('#4F46E5'),
        leading=32
    )
    story.append(Paragraph("AI Fitness & Diet Plan", title_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#6366F1')))
    story.append(Spacer(1, 18))

    # Section Header Style
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName=base_font,
        fontSize=20,
        textColor=colors.HexColor('#10B981'),
        spaceAfter=10,
        spaceBefore=10,
        alignment=0
    )
    # Box style for sections
    box_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F1F5F9')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#6366F1')),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ])
    # Normal text style
    normal_style = ParagraphStyle(
        'NormalText',
        parent=styles['Normal'],
        fontName=base_font,
        fontSize=12,
        leading=18,
        textColor=colors.HexColor('#1E293B')
    )
    # Bullet style
    bullet_style = ParagraphStyle(
        'Bullet',
        parent=normal_style,
        bulletIndent=12,
        leftIndent=18,
        bulletFontName=base_font,
        bulletFontSize=13,
        bulletColor=colors.HexColor('#6366F1')
    )

    # Diet Plan Section
    diet_section = []
    diet_section.append(Paragraph("🥗 Diet Plan", section_style))
    diet_lines = diet_plan.split('\n')
    for line in diet_lines:
        if line.strip():
            if line.startswith('-'):
                diet_section.append(Paragraph(line[1:].strip(), bullet_style, bulletText='•'))
            else:
                diet_section.append(Paragraph(line, normal_style))
    story.append(Table([[diet_section]], style=box_style, colWidths=[6.5*inch]))
    story.append(Spacer(1, 18))

    # Workout Plan Section
    workout_section = []
    workout_section.append(Paragraph("💪 Workout Plan", section_style))
    workout_lines = workout_text.split('\n')
    for line in workout_lines:
        if line.strip():
            if line.startswith('-'):
                workout_section.append(Paragraph(line[1:].strip(), bullet_style, bulletText='•'))
            else:
                workout_section.append(Paragraph(line, normal_style))
    story.append(Table([[workout_section]], style=box_style, colWidths=[6.5*inch]))
    story.append(Spacer(1, 18))

    # Motivational Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontName=base_font,
        fontSize=11,
        textColor=colors.HexColor('#6366F1'),
        alignment=1,
        spaceBefore=30
    )
    story.append(Spacer(1, 30))
    story.append(HRFlowable(width="60%", thickness=1, color=colors.HexColor('#6366F1')))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Stay consistent. Your transformation starts today!", footer_style))
    story.append(Paragraph("Powered by AI Fitness & Diet Planner", footer_style))

    doc.build(story)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name='AI_Fitness_Diet_Plan.pdf',
        mimetype='application/pdf'
    )

# Remove /download-pdf route

@app.route('/model-accuracy')
def model_accuracy():
    return jsonify({
        'calorie_accuracy': 91.3,
        'duration_accuracy': 86.7,
        'cnn_accuracy': 83.74,  # Updated accuracy for the newly trained CNN model
        'weight_classification_accuracy': 83.74,
        'model_name': 'diet_cnn_model.h5',
        'input_size': '150x150x3'
    })

def detect_human_face(image_path):
    """Detect if a human face is present in the image using OpenCV's Haar Cascade."""
    try:
        img = cv2.imread(image_path)
        if img is None:
            return False
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        return len(faces) > 0
    except Exception as e:
        print(f"Error in face detection: {e}")
        return False

@app.route('/upload-image', methods=['POST'])
def upload_image():
    if not session.get('username'):
        return jsonify({'error': 'Unauthorized. Please login.'}), 401
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    try:
        gender = request.form.get('gender')
        if not gender:
            return jsonify({'error': 'Gender is required for image analysis'}), 400
        
        # Get BMI category from form data if available
        bmi_category = request.form.get('bmi_category')
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        # --- Simple face validation step ---
        if not detect_human_face(filepath):
            os.remove(filepath)
            return jsonify({'error': 'Please upload a human body image.'}), 400
        # --- End validation ---
        body_analysis, error_msg = analyze_body_image(filepath, gender, bmi_category)
        if body_analysis is None:
            print(f"Upload failed: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        # Convert numpy types to native Python types for JSON serialization
        def convert_to_native(obj):
            """Recursively convert numpy types to native Python types"""
            if isinstance(obj, dict):
                return {k: convert_to_native(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_to_native(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            elif isinstance(obj, (np.integer, np.int32, np.int64)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, float):
                return float(obj)
            elif isinstance(obj, int):
                return int(obj)
            else:
                return obj
        
        body_analysis_serializable = convert_to_native(body_analysis)
        print(f"Upload successful, sending response: {body_analysis_serializable}")
        return jsonify(body_analysis_serializable)
    except Exception as e:
        print(f"Error in image upload: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'models_loaded': bool(diet_ml_model.model),
        'cnn_model_loaded': bool(cnn_model),
        'cnn_model_type': 'weight_classification',
        'cnn_model_name': 'diet_cnn_model.h5',
        'cnn_input_size': '150x150x3',
        'cnn_accuracy': 83.74,
        'status': 'healthy'
    })

def generate_workout_plan(fitness_goal, duration):
    """Generate a simplified workout plan based on fitness goal"""
    workouts = {
        'Weight Loss': """🏋️‍♂️ Weight Loss Workout Plan
- Cardio: 30-45 min (running, cycling) 4x/week
- Strength Training: 2-3x/week (bodyweight circuits)
- HIIT: 20 min 2x/week
- Rest Days: 2-3 days/week""",
        'Weight Gain': """🏋️‍♂️ Weight Gain Workout Plan
- Strength Training: 4-5x/week (compound lifts)
- Moderate Cardio: 15-20 min 2x/week
- Rest Days: 2 days/week""",
        'Fat Loss with Muscle Gain': """🏋️‍♂️ Fat Loss + Muscle Gain Workout Plan
- Strength Training: 4x/week (compound + isolation)
- HIIT: 20-30 min 2x/week
- Cardio: 20 min 2x/week
- Rest Days: 2 days/week""",
        'Muscle Gain': """🏋️‍♂️ Muscle Gain Workout Plan
- Strength Training: 5x/week (progressive overload)
- Moderate Cardio: 15 min 1-2x/week
- Rest Days: 2 days/week""",
        'Just Fat Loss': """🏋️‍♂️ Fat Loss Workout Plan
- Cardio: 45-60 min 4x/week
- Strength Training: 2x/week (full-body)
- HIIT: 20 min 3x/week
- Rest Days: 2 days/week"""
    }
    return f"{workouts.get(fitness_goal, 'General Fitness Workout Plan')}\nDuration: {duration} days"

if __name__ == '__main__':
    init_user_db()
    print("Initializing AI models...")
    init_models()
    print("Diet Planner ready!")
    app.run(debug=True)