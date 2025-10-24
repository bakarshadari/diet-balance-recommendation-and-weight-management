import numpy as np
import pandas as pd
import joblib
from flask import Flask, request, render_template, redirect, url_for, flash, session, jsonify
from sklearn.preprocessing import LabelEncoder
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from sqlalchemy import func
import functools # Needed for custom decorators like admin_required

# IMPORTANT: Import PyMySQL for MySQLdb compatibility with SQLAlchemy
import pymysql
pymysql.install_as_MySQLdb()

# Bilow Flask app
app = Flask(__name__)

# Habeeya Secret Key (muhiim u ah sessions iyo flash messages)
# Ku BEDDEL tan furaha GAAR AH oo ADAG ka hor inta aanad u gudin wax soo saar
app.config['SECRET_KEY'] = 'YOUR_SUPER_SECURE_AND_UNIQUE_SECRET_KEY_FOR_DIET_PRO' # <<< WAA INAAD TAN BEDDELAA!
print("DEBUG: Secret Key configured.")

# Habeeya SQLAlchemy (Database configuration for MySQL)
# Format: 'mysql+pymysql://username:password@host:port/database_name'
# Hubi haddii root uusan lahayn password: 'mysql+pymysql://root:@localhost:3306/diet_prediction_db'
# Haddii root-kaagu leeyahay password, tusaale ahaan 'myrootpass': 'mysql+pymysql://root:myrootpass@localhost:3306/diet_prediction_db'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost:3306/diet_prediction_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
print(f"DEBUG: SQLAlchemy configured with URI: {app.config['SQLALCHEMY_DATABASE_URI']}")

# Habeeya Flask-Login
login_manager = LoginManager(app)
login_manager.login_view = 'login_page' # Waa route-ka loo wareejinayo user-ka haddii uusan login ahayn
login_manager.login_message_category = 'info'
login_manager.login_message = 'Please log in to access this page.'
print("DEBUG: Flask-Login configured.")

# --- Jinja2 Custom Global Functions ---
# Tani waxay ka dhigaysaa 'isinstance', User, Admin, Coach laga heli karo templates-ka
@app.context_processor
def inject_globals():
    return dict(
        isinstance=isinstance,
        User=User,
        Admin=Admin,
        Coach=Coach,
        current_user=current_user # Si toos ah uga gudbi current_user haddii aysan Jinja2 weli lahayn
    )
print("DEBUG: Jinja2 context processors configured.")

# --- Database Models ---

# Admin Model
class Admin(db.Model, UserMixin):
    __tablename__ = 'admins'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        print(f"DEBUG: Hashed password for Admin '{self.username}'.")

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"Admin('{self.username}')"

# Coach Model
class Coach(db.Model):
    __tablename__ = 'coaches'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    specialty = db.Column(db.String(255))
    contact_info = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    # Relationships
    assigned_users = db.relationship('User', backref='assigned_coach', lazy=True)
    recommendations_given = db.relationship('CoachRecommendation', backref='coach', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        print(f"DEBUG: Hashed password for Coach '{self.username}'.")

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"Coach('{self.name}', '{self.specialty}')"

# User Model
class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('coaches.id'), nullable=True) # User can opt not to have a coach

    # Relationships
    predictions = db.relationship('Prediction', backref='user', lazy=True)
    received_recommendations = db.relationship('CoachRecommendation', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        print(f"DEBUG: Hashed password for User '{self.username}'.")

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"User('{self.username}')"

# Prediction Model
class Prediction(db.Model):
    __tablename__ = 'predictions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    weight_kg = db.Column(db.DECIMAL(5,2), nullable=False)
    height_cm = db.Column(db.DECIMAL(5,2), nullable=False)
    bmi = db.Column(db.DECIMAL(4,2), nullable=False)
    bmi_category = db.Column(db.String(50), nullable=False)
    existing_conditions = db.Column(db.String(255), nullable=False)
    food_preferences = db.Column(db.String(255), nullable=False)
    exercise_level = db.Column(db.String(255), nullable=False)
    dietary_habits = db.Column(db.String(255), nullable=False)
    weight_goal = db.Column(db.String(50), nullable=False)
    predicted_diet = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self):
        return f"Prediction('{self.name}', '{self.predicted_diet}', '{self.timestamp}')"

# Coach Recommendation Model
class CoachRecommendation(db.Model):
    __tablename__ = 'coach_recommendations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('coaches.id'), nullable=False)
    recommendation_text = db.Column(db.Text, nullable=False)
    recommendation_date = db.Column(db.DateTime, default=db.func.current_timestamp())

    def __repr__(self):
        return f"CoachRecommendation(User: {self.user_id}, Coach: {self.coach_id}, Date: {self.recommendation_date})"

print("DEBUG: All Database Models defined.")

# --- User loader function for Flask-Login ---
@login_manager.user_loader
def load_user(user_id):
    try:
        # Crucial order: Try to load as Admin first if ID conflicts are expected
        # Or if Admin IDs are distinct (e.g., higher range) you could optimize
        admin = Admin.query.get(int(user_id))
        if admin:
            print(f"DEBUG: load_user: Found Admin with ID {user_id}: {admin.username}")
            return admin
        
        # Then, try to load as a regular User
        user = User.query.get(int(user_id))
        if user:
            print(f"DEBUG: load_user: Found User with ID {user_id}: {user.username}")
            return user
        
        print(f"DEBUG: load_user: No User or Admin found for ID {user_id}.")
        return None
    except (ValueError, TypeError) as e:
        print(f"ERROR: load_user received invalid user_id: '{user_id}'. Error: {e}")
        return None

print("DEBUG: Flask-Login user loader configured.")

# --- Custom Decorator for Admin Access ---
def admin_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        # Ensure user is authenticated AND is an instance of Admin
        if not current_user.is_authenticated or not isinstance(current_user, Admin):
            flash('Admin access required. Please log in as an administrator.', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function
print("DEBUG: Admin required decorator defined.")

# --- Model Loading (Machine Learning Model) ---
model_path = 'model/xgboost_model.pkl' # Hubi wadada saxda ah ee model-kaaga
try:
    model = joblib.load(model_path)
    print(f"✅ ML Model loaded successfully from {model_path}")
except FileNotFoundError:
    print(f"❌ ERROR: Model file not found at {model_path}. Prediction functionality will be disabled.")
    model = None
except Exception as e:
    print(f"❌ ERROR: Failed to load ML model from {model_path}: {e}")
    model = None

# Column-yada categorical ee u baahan encoding
categorical_columns = [
    "Gender", "BMI_Category", "Existing_Conditions",
    "Food_Preferences", "Exercise_Level", "Dietary_Habits","weight_gain_or_weight_loss"
]

# Initialize and fit encoders with ALL possible categories from your training data.
dummy_data_for_encoders = {
    "Gender": ["Male", "Female"],
    "BMI_Category": ["Underweight", "Normal weight", "Overweight", "Obesity"],
    "Existing_Conditions": ["None", "Diabetes", "Hypertension", "Heart Disease", "Thyroid Issues", "Other"],
    "Food_Preferences": ["Vegetarian", "Non-Vegetarian", "Vegan", "Keto", "Paleo", "Pescatarian"],
    "Exercise_Level": ["Sedentary", "Lightly Active", "Moderately Active", "Very Active", "High", "Low", "Medium"],
    "Dietary_Habits": ["Regular Meals", "Snacking", "Irregular Meals", "Emotional Eating", "Regular", "Irregular", "Skipped"],
    "weight_gain_or_weight_loss": ["Weight Gain", "Weight Maintenance", "Weight Loss"]
}

label_encoders = {}
for col in categorical_columns:
    encoder = LabelEncoder()
    encoder.fit(dummy_data_for_encoders[col])
    label_encoders[col] = encoder
print("DEBUG: Label Encoders initialized for categorical columns.")

# --- Routes ---

@app.route('/')
def home():
    print("DEBUG: Accessing home page.")
    # Fetch all coaches to display on the home page
    all_coaches = Coach.query.all()
    print(f"DEBUG: Fetched {len(all_coaches)} coaches for Home page.")
    return render_template('Home.html', all_coaches=all_coaches) # Pass coaches to the template


@app.route('/submit_diet_request', methods=['POST'])
def submit_diet_request():
    if request.method == 'POST':
        print("DEBUG: Home page form submitted, redirecting to prediction page.")
        flash('Please fill out the prediction form.', 'info')
        return redirect(url_for('predict_page'))

# --- User Authentication Routes ---
@app.route('/login', methods=['GET', 'POST'])
def login_page():
    print("DEBUG: Entering login_page route.")
    # If any user type is authenticated, redirect
    if current_user.is_authenticated:
        print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' already authenticated, redirecting to home.")
        return redirect(url_for('home'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        username = username.strip() if username else None
        password = password.strip() if password else None

        print(f"DEBUG: Attempting user login for username: '{username}'.")
        user = User.query.filter_by(username=username).first()

        if user:
            if user.check_password(password):
                # Clear all other session data before logging in the new user type
                session.clear() 
                login_user(user, remember=True)
                flash('Logged in successfully!', 'success')
                next_page = request.args.get('next')
                print(f"DEBUG: Login successful for user '{username}'. Redirecting to: {next_page or url_for('home')}")
                return redirect(next_page or url_for('home'))
            else:
                print(f"DEBUG: Password mismatch for user '{username}'.")
                flash('Login Unsuccessful. Please check username and password', 'danger')
        else:
            print(f"DEBUG: User '{username}' not found in database.")
            flash('Login Unsuccessful. Please check username and password', 'danger')
    return render_template('login.html', title='Login')

@app.route('/signup', methods=['GET', 'POST'])
def signup_page():
    print("DEBUG: Entering signup_page route.")
    # If any user type is authenticated, redirect
    if current_user.is_authenticated:
        print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' already authenticated, redirecting to home.")
        return redirect(url_for('home'))

    coaches = Coach.query.all() # Get all coaches for the dropdown
    print(f"DEBUG: Fetched {len(coaches)} coaches for signup page.")

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        coach_id = request.form.get('coach_id')

        username = username.strip() if username else None
        password = password.strip() if password else None
        confirm_password = confirm_password.strip() if confirm_password else None
        coach_id = int(coach_id) if coach_id else None # Convert to int, or None if empty string

        if not all([username, password, confirm_password]):
            flash('All fields are required.', 'danger')
            return render_template('signup.html', title='Sign Up', coaches=coaches)

        if password != confirm_password:
            flash('Passwords do not match. Please try again.', 'danger')
            return render_template('signup.html', title='Sign Up', coaches=coaches)

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('That username already exists. Please choose a different one.', 'warning')
            return render_template('signup.html', title='Sign Up', coaches=coaches)

        new_user = User(username=username, coach_id=coach_id)
        new_user.set_password(password) # Password hashing handled in model
        db.session.add(new_user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        print(f"DEBUG: New user '{username}' registered with coach_id {coach_id}.")
        return redirect(url_for('login_page'))

    return render_template('signup.html', title='Sign Up', coaches=coaches)

# Logout Route (for any authenticated user type)
@app.route('/logout')
@login_required
def logout():
    username = current_user.username if current_user.is_authenticated else "unknown"
    logout_user() # Flask-Login handles clearing its session data
    # If there's any non-Flask-Login specific session data for coach, clear it too.
    # We explicitly manage 'coach_id' session key, so clear it here.
    if 'coach_id' in session:
        session.pop('coach_id', None)
        print("DEBUG: Cleared 'coach_id' from session during general logout.")

    flash('You have been logged out.', 'info')
    print(f"DEBUG: User '{username}' logged out.")
    return redirect(url_for('home'))

# --- Prediction Routes ---
@app.route('/predict')
@login_required
def predict_page():
    print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' accessing prediction page.")
    return render_template('predict.html', title='Prediction Form')

@app.route('/make_prediction', methods=['POST'])
@login_required
def make_prediction():
    print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' submitting prediction.")
    try:
        if model is None:
            flash("Model not loaded. Cannot make predictions. Please contact support.", 'danger')
            print("ERROR: ML Model is None during make_prediction.")
            return redirect(url_for('predict_page'))

        # Get form data
        name = request.form.get('name', '').strip()
        age = int(request.form.get('Age'))
        gender = request.form.get('Gender', '').strip()
        weight = float(request.form.get('Weight_Kg'))
        height = float(request.form.get('Height_Cm'))
        existing_conditions = request.form.get('Existing_Conditions', '').strip()
        food_preferences = request.form.get('Food_Preferences', '').strip()
        exercise_level = request.form.get('Exercise_Level', '').strip()
        dietary_habits = request.form.get('Dietary_Habits', '').strip()

        # Input validation for numerical fields
        if not (50 <= height <= 250): # Height in cm
            flash("Error: Please enter a realistic height in centimeters (e.g., 50-250 cm).", 'danger')
            print(f"ERROR: Invalid height received: {height}")
            return redirect(url_for('predict_page'))
        if not (20 <= weight <= 300): # Weight in kg
            flash("Error: Please enter a realistic weight in kilograms (e.g., 20-300 kg).", 'danger')
            print(f"ERROR: Invalid weight received: {weight}")
            return redirect(url_for('predict_page'))
        if not (1 <= age <= 120): # Age
            flash("Error: Please enter a realistic age (e.g., 1-120).", 'danger')
            print(f"ERROR: Invalid age received: {age}")
            return redirect(url_for('predict_page'))

        height_m = height / 100
        bmi = round(weight / (height_m ** 2), 2)

        if bmi < 18.5:
            bmi_category = "Underweight"
            weight_goal = 'Weight Gain'
        elif 18.5 <= bmi < 25:
            bmi_category = "Normal weight"
            weight_goal = 'Weight Maintenance'
        elif 25 <= bmi < 30:
            bmi_category = "Overweight"
            weight_goal = 'Weight Loss'
        else: # bmi >= 30
            bmi_category = "Obesity"
            weight_goal = 'Weight Loss'

        user_data_df = pd.DataFrame([{
            "Age": age,
            "Gender": gender,
            "Weight_Kg": weight,
            "Height_Cm": height,
            "BMI": bmi,
            "BMI_Category": bmi_category,
            "Existing_Conditions": existing_conditions,
            "Food_Preferences": food_preferences,
            "Exercise_Level": exercise_level,
            "Dietary_Habits": dietary_habits,
            "weight_gain_or_weight_loss": weight_goal
        }])
        print(f"DEBUG: DataFrame prepared for prediction: {user_data_df.to_dict('records')}")

        for col in categorical_columns:
            if col in user_data_df.columns:
                try:
                    user_data_df[col] = label_encoders[col].transform(user_data_df[col])
                    print(f"DEBUG: Encoded column '{col}'.")
                except ValueError as ve:
                    problem_value = user_data_df[col].iloc[0]
                    flash(f"Unknown category for {col}: '{problem_value}'. Please check your input.", 'danger')
                    print(f"ERROR: Encoding failed for column '{col}' with value '{problem_value}'. Error: {ve}")
                    return redirect(url_for('predict_page'))

        prediction_result_array = model.predict(user_data_df)
        diet_mapping = {
            0: "Balanced Vegetarian Diet",
            1: "Caloric Deficit, High-Protein Diet",
            2: "General Balanced Diet",
            3: "Low-Carb, High-Fiber Diet",
            4: "Low-Sodium, High-Potassium Diet",
            5: "Plant-Based Diet (Rich in Protein)",
            6: "Weight Loss Diet (High Protein, Low Sugar)"
        }

        predicted_diet_name = diet_mapping.get(prediction_result_array[0], "Unknown Diet. Please contact support.")
        print(f"DEBUG: Predicted diet: {predicted_diet_name}")

        new_prediction = Prediction(
            user_id=current_user.id,
            name=name,
            age=age,
            gender=gender,
            weight_kg=weight,
            height_cm=height,
            bmi=bmi,
            bmi_category=bmi_category,
            existing_conditions=existing_conditions,
            food_preferences=food_preferences,
            exercise_level=exercise_level,
            dietary_habits=dietary_habits,
            weight_goal=weight_goal,
            predicted_diet=predicted_diet_name
        )
        db.session.add(new_prediction)
        db.session.commit()
        flash('Prediction saved successfully! See your results below.', 'success')
        print(f"DEBUG: Prediction saved for user '{current_user.username}'.")

        return render_template(
            "result.html",
            prediction_result=predicted_diet_name,
            name=name,
            bmi=bmi,
            bmi_category=bmi_category,
            weight_goal=weight_goal
        )

    except ValueError as ve:
        print(f"ERROR: ValueError during prediction: {ve}")
        flash(f"Input error: {ve}. Please ensure all numerical fields are entered correctly.", 'danger')
        return redirect(url_for('predict_page'))
    except Exception as e:
        print(f"ERROR: Unhandled exception during prediction: {e}")
        import traceback
        traceback.print_exc()
        flash(f"An unexpected error occurred: {e}. Please ensure all fields are filled correctly.", 'danger')
        return redirect(url_for('predict_page'))

@app.route('/result')
@login_required
def result_page():
    flash("No new prediction result to display. Please use the prediction form.", 'info')
    return redirect(url_for('predict_page'))

@app.route('/my_predictions')
@login_required
def my_predictions():
    print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' accessing my_predictions page.")
    # Ensure only regular users access this page, or handle admin/coach view separately if needed
    if not isinstance(current_user, User):
        flash("This page is for regular users. Please log in as a user or access your respective dashboard.", "warning")
        if isinstance(current_user, Admin):
            return redirect(url_for('admin_dashboard'))
        elif 'coach_id' in session: # If a coach is logged in via session
            return redirect(url_for('coach_dashboard'))
        else:
            return redirect(url_for('home')) # Default redirect for other non-users

    user_predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.timestamp.desc()).all()
    
    user_recommendations = []
    if current_user.coach_id: # Only fetch if the user has an assigned coach
        print(f"DEBUG: Fetching recommendations for user '{current_user.username}' from coach ID {current_user.coach_id}.")
        user_recommendations = CoachRecommendation.query.filter_by(
            user_id=current_user.id,
            coach_id=current_user.coach_id # Muhiim: Hubi in talada uu bixiyay coach-ka loo xilsaaray user-ka
        ).order_by(CoachRecommendation.recommendation_date.desc()).all()
    else:
        print(f"DEBUG: User '{current_user.username}' has no assigned coach.")

    return render_template('my_predictions.html',
                           predictions=user_predictions,
                           recommendations=user_recommendations, # <<-- Tan ayaa lagu gudbinayaa template-ka
                           title="My Diet Predictions & Recommendations")


# --- Coach Authentication and Dashboard Routes ---

@app.route('/coach_signup', methods=['GET', 'POST'])
def coach_signup_page():
    print("DEBUG: Entering coach_signup_page route.")
    # If any user type is authenticated, redirect them
    if current_user.is_authenticated:
        flash('You are already logged in as a user or admin. Please log out first.', 'info')
        return redirect(url_for('home'))
    if 'coach_id' in session: # Check if a coach is already logged in via session
        flash('You are already logged in as a coach.', 'info')
        return redirect(url_for('coach_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        name = request.form.get('name')
        specialty = request.form.get('specialty')
        contact_info = request.form.get('contact_info')

        username = username.strip() if username else None
        password = password.strip() if password else None
        confirm_password = confirm_password.strip() if confirm_password else None
        name = name.strip() if name else None
        specialty = specialty.strip() if specialty else None
        contact_info = contact_info.strip() if contact_info else None

        if not all([username, password, confirm_password, name]):
            flash('Please fill all required fields (Username, Password, Name).', 'danger')
            return render_template('coach_signup.html', title='Coach Sign Up')

        if password != confirm_password:
            flash('Passwords do not match. Please try again.', 'danger')
            return render_template('coach_signup.html', title='Coach Sign Up')

        existing_coach = Coach.query.filter_by(username=username).first()
        if existing_coach:
            flash('Username already exists for a coach. Please choose another.', 'warning')
            return render_template('coach_signup.html', title='Coach Sign Up')

        new_coach = Coach(username=username, name=name, specialty=specialty, contact_info=contact_info)
        new_coach.set_password(password)
        db.session.add(new_coach)
        db.session.commit()

        flash('Coach account created successfully! You can now log in.', 'success')
        print(f"DEBUG: New coach '{username}' registered.")
        return redirect(url_for('coach_login'))

    return render_template('coach_signup.html', title='Coach Sign Up')

@app.route('/coach_login', methods=['GET', 'POST'])
def coach_login():
    print("DEBUG: Entering coach_login route.")
    # If any user type is authenticated, redirect
    if current_user.is_authenticated:
        flash(f"You are already logged in as a {current_user.__class__.__name__}. Please log out first.", 'info')
        return redirect(url_for('home')) # Redirect to home if a user/admin is logged in
    # If coach is already in session, redirect to dashboard
    if 'coach_id' in session:
        print("DEBUG: Coach already in session, redirecting to coach_dashboard.")
        return redirect(url_for('coach_dashboard'))


    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        username = username.strip() if username else None
        password = password.strip() if password else None

        print(f"DEBUG: Attempting coach login for username: '{username}'.")
        coach = Coach.query.filter_by(username=username).first()

        if coach and coach.check_password(password):
            # Clear Flask-Login session if it exists (e.g., if a user was logged in previously)
            # This is important for single-login per session
            if current_user.is_authenticated: # This checks if Flask-Login has a user, not necessarily the current type
                logout_user() 
                print("DEBUG: Cleared Flask-Login session for previous user type.")

            session.clear() # Clear ALL session data to ensure a clean coach session
            session['coach_id'] = coach.id # Store coach ID in session
            flash('Logged in as coach successfully!', 'success')
            print(f"DEBUG: Coach '{username}' logged in. Coach ID: {coach.id}")
            return redirect(url_for('coach_dashboard'))
        else:
            print(f"DEBUG: Invalid coach credentials for '{username}'.")
            flash('Invalid coach username or password.', 'danger')
    return render_template('coach_login.html', title='Coach Login')

@app.route('/coach_dashboard')
def coach_dashboard():
    print("DEBUG: Entering coach_dashboard route.")
    if 'coach_id' not in session:
        print("DEBUG: No coach_id in session, redirecting to coach_login.")
        flash('Please log in as a coach to access this page.', 'warning')
        return redirect(url_for('coach_login'))

    coach_id = session['coach_id']
    current_coach = Coach.query.get(coach_id)

    if not current_coach:
        print(f"ERROR: Coach with ID {coach_id} not found despite being in session. Clearing session.")
        flash('Coach account not found. Please log in again.', 'danger')
        session.pop('coach_id', None) # Clear invalid session
        return redirect(url_for('coach_login'))
    print(f"DEBUG: Coach '{current_coach.username}' accessing dashboard.")

    assigned_users_data_list = []

    # Get all users assigned to this coach
    assigned_users_raw = User.query.filter_by(coach_id=coach_id).all()
    print(f"DEBUG: Found {len(assigned_users_raw)} users assigned to coach {coach_id}.")

    for user_obj in assigned_users_raw:
        # Get the latest prediction for each user
        latest_prediction = Prediction.query.filter_by(user_id=user_obj.id)\
                                      .order_by(Prediction.timestamp.desc())\
                                      .first()
        
        # Initialize prediction_data as an empty dict or None if no prediction exists
        prediction_data = {}
        if latest_prediction:
            # Convert the SQLAlchemy Prediction object to a dictionary for consistency with template access
            prediction_data = {
                'id': latest_prediction.id,
                'user_id': latest_prediction.user_id,
                'name': latest_prediction.name,
                'age': latest_prediction.age,
                'gender': latest_prediction.gender,
                'weight_kg': latest_prediction.weight_kg,
                'height_cm': latest_prediction.height_cm,
                'bmi': latest_prediction.bmi,
                'bmi_category': latest_prediction.bmi_category,
                'existing_conditions': latest_prediction.existing_conditions,
                'food_preferences': latest_prediction.food_preferences,
                'exercise_level': latest_prediction.exercise_level,
                'dietary_habits': latest_prediction.dietary_habits,
                'weight_goal': latest_prediction.weight_goal,
                'predicted_diet': latest_prediction.predicted_diet,
                'timestamp': latest_prediction.timestamp
            }
            print(f"DEBUG: Latest prediction for user {user_obj.username}: {prediction_data.get('predicted_diet', 'N/A')}")
        else:
            print(f"DEBUG: No predictions found for user {user_obj.username}.")
        
        # Fetch recommendations for this specific user from this coach
        user_recommendations = CoachRecommendation.query.filter_by(
            user_id=user_obj.id,
            coach_id=coach_id
        ).order_by(CoachRecommendation.recommendation_date.desc()).all()
        print(f"DEBUG: Found {len(user_recommendations)} recommendations for user {user_obj.username}.")

        assigned_users_data_list.append({
            'user_info': user_obj, # This is the User object
            'latest_prediction': prediction_data, # This is a dictionary
            'recommendations_given': user_recommendations # List of CoachRecommendation objects
        })

    return render_template('coach.html',
                           coach_info=current_coach,
                           assigned_users=assigned_users_data_list,
                           title="Coach Dashboard")
@app.route('/coach_profile/<int:coach_id>')
def coach_profile(coach_id):
    print(f"DEBUG: Accessing coach profile for ID: {coach_id}.")
    
    coach = Coach.query.get(coach_id)
    if not coach:
        flash(f"Coach with ID {coach_id} not found.", 'danger')
        print(f"ERROR: Coach ID {coach_id} not found for profile view.")
        return redirect(url_for('home'))

    # Fetch recent users assigned to this coach
    # We will get User objects directly and then find their latest prediction in the loop
    # This avoids the complex subquery unpacking issue.
    # Order by user ID to get a consistent "recent" list
    recent_assigned_users_objs = User.query.filter_by(coach_id=coach_id).order_by(User.id.desc()).limit(5).all()
    print(f"DEBUG: Found {len(recent_assigned_users_objs)} recent users for coach {coach_id}.")

    recent_users_data = []
    for user_obj in recent_assigned_users_objs:
        # Get the latest prediction for each user
        latest_prediction = Prediction.query.filter_by(user_id=user_obj.id)\
                                      .order_by(Prediction.timestamp.desc())\
                                      .first()
        
        prediction_info = {} # Default to empty dict if no prediction
        if latest_prediction:
            # Convert Prediction object to a dictionary for easier access in template
            prediction_info = {
                'id': latest_prediction.id,
                'user_id': latest_prediction.user_id,
                'name': latest_prediction.name,
                'age': latest_prediction.age,
                'gender': latest_prediction.gender,
                'weight_kg': latest_prediction.weight_kg,
                'height_cm': latest_prediction.height_cm,
                'bmi': latest_prediction.bmi,
                'bmi_category': latest_prediction.bmi_category,
                'existing_conditions': latest_prediction.existing_conditions,
                'food_preferences': latest_prediction.food_preferences,
                'exercise_level': latest_prediction.exercise_level,
                'dietary_habits': latest_prediction.dietary_habits,
                'weight_goal': latest_prediction.weight_goal,
                'predicted_diet': latest_prediction.predicted_diet,
                'timestamp': latest_prediction.timestamp
            }
            print(f"DEBUG: Latest prediction for user {user_obj.username}: {prediction_info.get('predicted_diet', 'N/A')}")
        else:
            print(f"DEBUG: No predictions found for user {user_obj.username}.")
        
        recent_users_data.append({
            'user_info': user_obj, # User SQLAlchemy object
            'latest_prediction': prediction_info # Dictionary (could be empty)
        })
    
    # Image path for the coach, using the same logic as Home.html
    coach_image_path = url_for('static', filename=f'images/coach-{(coach.id % 4 + 1)}.jpeg')

    return render_template('coach_profile.html',
                           coach=coach,
                           coach_image_path=coach_image_path,
                           recent_users=recent_users_data, # This is the list of dictionaries
                           title=f"Profile: {coach.name}")
@app.route('/coach_logout')
def coach_logout():
    print("DEBUG: Entering coach_logout route.")
    # If the coach is currently Flask-Login's current_user (e.g., if coach was made an Admin for testing), log them out
    if current_user.is_authenticated and isinstance(current_user, Coach): # This check is more specific
         logout_user()
         print("DEBUG: Flask-Login Coach user logged out via coach_logout.")

    session.pop('coach_id', None) # Always clear the custom coach_id from session
    flash('You have been logged out as coach.', 'info')
    return redirect(url_for('coach_login'))


# --- API Endpoint for Submitting Recommendations (Used by coach.html JavaScript) ---
@app.route('/api/submit_recommendation', methods=['POST'])
def submit_recommendation():
    print("DEBUG: Received API request to submit recommendation.")
    # Check if coach is logged in via session
    if 'coach_id' not in session:
        print("DEBUG: Coach not logged in for submit_recommendation API.")
        return jsonify({'success': False, 'message': 'Coach not logged in'}), 401

    coach_id = session['coach_id']
    data = request.get_json()
    user_id = data.get('user_id')
    recommendation_text = data.get('recommendation')

    if not all([user_id, recommendation_text]):
        print(f"DEBUG: Missing data for recommendation. user_id: {user_id}, text provided: {bool(recommendation_text)}")
        return jsonify({'success': False, 'message': 'Missing user ID or recommendation text'}), 400

    # Verify if the user_id is actually assigned to this coach
    user_to_recommend = User.query.filter_by(id=user_id, coach_id=coach_id).first()
    if not user_to_recommend:
        print(f"WARNING: Coach {coach_id} attempted to recommend to unassigned user {user_id}.")
        return jsonify({'success': False, 'message': 'User not assigned to this coach or user does not exist.'}), 403

    try:
        new_recommendation = CoachRecommendation(
            user_id=user_id,
            coach_id=coach_id,
            recommendation_text=recommendation_text
        )
        db.session.add(new_recommendation)
        db.session.commit()
        print(f"DEBUG: Coach {coach_id} submitted recommendation for User {user_id} successfully.")
        return jsonify({'success': True, 'message': 'Recommendation submitted successfully'})
    except Exception as e:
        print(f"ERROR: Exception submitting recommendation: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'Database error occurred. Please try again.'}), 500


# --- Admin Dashboard Routes ---
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    print("DEBUG: Entering admin_login route.")
    # If any user type is already authenticated via Flask-Login, redirect
    if current_user.is_authenticated:
        flash(f"You are already logged in as a {current_user.__class__.__name__}. Please log out first.", 'info')
        return redirect(url_for('home')) # Redirect to home if a user/admin is logged in
    # If coach is in session, redirect
    if 'coach_id' in session:
        flash("You are already logged in as a coach. Please log out first.", 'info')
        return redirect(url_for('coach_dashboard'))


    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        username = username.strip() if username else None
        password = password.strip() if password else None

        print(f"DEBUG: Attempting admin login for username: '{username}'.")
        admin_user = Admin.query.filter_by(username=username).first()
        if admin_user and admin_user.check_password(password):
            # Clear Flask-Login session if it exists (e.g., if a user was logged in previously)
            if current_user.is_authenticated: # This checks if Flask-Login has a user, not necessarily the current type
                logout_user() 
                print("DEBUG: Cleared Flask-Login session for previous user type.")
            
            # Clear ALL session data to ensure a clean admin session
            session.clear()
            login_user(admin_user) # Log in the admin using Flask-Login
            flash('Logged in as Admin!', 'success')
            print(f"DEBUG: Admin '{username}' logged in successfully.")
            return redirect(url_for('admin_dashboard'))
        else:
            print(f"DEBUG: Invalid admin credentials for '{username}'.")
            flash('Invalid admin username or password.', 'danger')
    return render_template('admin_login.html', title='Admin Login')

@app.route('/admin_dashboard')
@admin_required # Use the custom decorator for access control
def admin_dashboard():
    print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' accessing admin_dashboard.")
    total_users = User.query.count()
    total_coaches = Coach.query.count()
    total_predictions = Prediction.query.count()
    
    all_coaches = Coach.query.all()
    all_users = User.query.all()

    return render_template('admin_dashboard.html',
                           title='Admin Dashboard',
                           total_users=total_users,
                           total_coaches=total_coaches,
                           total_predictions=total_predictions,
                           all_coaches=all_coaches,
                           all_users=all_users)

@app.route('/admin/create_user', methods=['GET', 'POST'])
@admin_required
def admin_create_user():
    print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' accessing admin_create_user.")
    coaches = Coach.query.all() # For assigning a coach to the new user

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        coach_id = request.form.get('coach_id')

        username = username.strip() if username else None
        password = password.strip() if password else None
        coach_id = int(coach_id) if coach_id else None

        if not username or not password:
            flash('Username and Password are required.', 'danger')
            return render_template('admin_create_user.html', coaches=coaches)

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'warning')
            return render_template('admin_create_user.html', coaches=coaches)

        new_user = User(username=username, coach_id=coach_id)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash(f'User {username} created successfully!', 'success')
        print(f"DEBUG: Admin '{current_user.username}' created user '{username}'.")
        return redirect(url_for('admin_dashboard'))

    return render_template('admin_create_user.html', title='Create User', coaches=coaches)


@app.route('/admin/create_coach', methods=['GET', 'POST'])
@admin_required
def admin_create_coach():
    print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' accessing admin_create_coach.")
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        name = request.form.get('name')
        specialty = request.form.get('specialty')
        contact_info = request.form.get('contact_info')

        username = username.strip() if username else None
        password = password.strip() if password else None
        confirm_password = confirm_password.strip() if confirm_password else None
        name = name.strip() if name else None
        specialty = specialty.strip() if specialty else None
        contact_info = contact_info.strip() if contact_info else None


        if not all([username, password, confirm_password, name]):
            flash('Please fill all required fields (Username, Password, Name).', 'danger')
            return render_template('admin_create_coach.html')

        if password != confirm_password:
            flash('Passwords do not match. Please try again.', 'danger')
            return render_template('admin_create_coach.html')

        existing_coach = Coach.query.filter_by(username=username).first()
        if existing_coach:
            flash('Coach username already exists. Please choose another.', 'warning')
            return render_template('admin_create_coach.html')

        new_coach = Coach(username=username, name=name, specialty=specialty, contact_info=contact_info)
        new_coach.set_password(password)
        db.session.add(new_coach)
        db.session.commit()

        flash(f'Coach {name} created successfully!', 'success')
        print(f"DEBUG: Admin '{current_user.username}' created coach '{name}'.")
        return redirect(url_for('admin_dashboard'))

    return render_template('admin_create_coach.html', title='Create Coach')


@app.route('/admin/assign_coach/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def admin_assign_coach(user_id):
    print(f"DEBUG: {current_user.__class__.__name__} '{current_user.username}' accessing admin_assign_coach for user ID {user_id}.")
    user = User.query.get_or_404(user_id) # Get user or return 404
    coaches = Coach.query.all()

    if request.method == 'POST':
        coach_id = request.form.get('coach_id')
        user.coach_id = int(coach_id) if coach_id else None # Assign or unassign (set to None if empty)
        db.session.commit()
        flash(f'Coach assigned to {user.username} successfully!', 'success')
        print(f"DEBUG: Admin '{current_user.username}' assigned coach_id {user.coach_id} to user '{user.username}'.")
        return redirect(url_for('admin_dashboard'))

    return render_template('admin_assign_coach.html', title='Assign Coach', user=user, coaches=coaches)

@app.route('/admin/edit_coach/<int:coach_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_coach(coach_id):
    coach = Coach.query.get_or_404(coach_id)
    if request.method == 'POST':
        coach.username = request.form.get('username').strip()
        coach.name = request.form.get('name').strip()
        coach.specialty = request.form.get('specialty').strip()
        coach.contact_info = request.form.get('contact_info').strip()
        
        # Optionally handle password change if a password field is provided
        new_password = request.form.get('password')
        if new_password:
            coach.set_password(new_password.strip())
            
        db.session.commit()
        flash(f'Coach {coach.name} updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin_edit_coach.html', title='Edit Coach', coach=coach) # Create this template

@app.route('/admin/delete_coach/<int:coach_id>', methods=['POST'])
@admin_required
def admin_delete_coach(coach_id):
    coach = Coach.query.get_or_404(coach_id)
    try:
        db.session.delete(coach)
        db.session.commit()
        flash(f'Coach {coach.name} deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting coach {coach.name}: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/edit_user/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_user(user_id):
    user = User.query.get_or_404(user_id)
    coaches = Coach.query.all() # To allow changing assigned coach
    if request.method == 'POST':
        user.username = request.form.get('username').strip()
        coach_id = request.form.get('coach_id')
        user.coach_id = int(coach_id) if coach_id else None

        # Optionally handle password change if a password field is provided
        new_password = request.form.get('password')
        if new_password:
            user.set_password(new_password.strip())

        db.session.commit()
        flash(f'User {user.username} updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin_edit_user.html', title='Edit User', user=user, coaches=coaches) # Create this template


@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    try:
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.username} deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user {user.username}: {e}', 'danger')
    return redirect(url_for('admin_dashboard'))

# --- Run app ---
if __name__ == '__main__':
    with app.app_context():
        print("DEBUG: Running db.create_all()...")
        db.create_all() # This creates all tables defined by SQLAlchemy models if they don't exist
        print("DEBUG: Database tables created/checked.")

        # --- IMPORTANT: Create a default Admin if none exists ---
        if Admin.query.count() == 0:
            print("INFO: No admin found. Creating a default admin 'admin' with password 'adminpass'.")
            default_admin = Admin(username='admin')
            default_admin.set_password('adminpass') # !!! KAN WAA INAAD BEDDELAA MARKAD PRODUCTION UGA SOO SAARTO !!!
            db.session.add(default_admin)
            db.session.commit()
            print("INFO: Default admin 'admin' created.")
        else:
            print(f"INFO: {Admin.query.count()} Admin(s) already exist in DB.")

        # --- Example: Add a dummy coach if no coaches exist (for testing) ---
        if Coach.query.count() == 0:
            print("INFO: No coaches found. Adding a dummy coach 'coach1' with password 'coachpass'.")
            dummy_coach = Coach(
                username='coach1',
                name='Dr. Amina Mohamed',
                specialty='Clinical Dietitian',
                contact_info='amina.m@example.com'
            )
            dummy_coach.set_password('coachpass') # !!! KAN BEDDEL HADDIAD PRODUCTION UGU TALAGASHO !!!
            db.session.add(dummy_coach)
            db.session.commit()
            print("INFO: Dummy coach 'coach1' added.")
        else:
            print(f"INFO: {Coach.query.count()} Coach(es) already exist in DB.")

    if model is None:
        print("⚠️ WARNING: ML Model not loaded. Prediction functionality will be disabled or limited.")
    else:
        print("🚀 Starting Flask server on http://localhost:5000 ...")
        app.run(debug=True, host='0.0.0.0', port=5000)