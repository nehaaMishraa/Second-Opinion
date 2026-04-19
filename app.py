import os
import markdown2
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# NEW: Make sure to import CaseMessage here!
from models import db, User, MedicalCase, CaseMessage

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index(): return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'error')
            return redirect(url_for('register'))
        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        db.session.add(User(username=username, password=hashed_pw))
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and check_password_hash(user.password, request.form.get('password')):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Login failed.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_cases = MedicalCase.query.filter_by(user_id=current_user.id).order_by(MedicalCase.id.desc()).all()
    return render_template('dashboard.html', cases=user_cases)

@app.route('/new_case', methods=['GET', 'POST'])
@login_required
def new_case():
    if request.method == 'POST':
        title = request.form.get('title')
        past_history = request.form.get('past_history')
        current_rec = request.form.get('current_recommendation')
        preferences = request.form.get('preferences')
        
        pdf_text = ""
        pdf_file = request.files.get('medical_pdf')
        if pdf_file and pdf_file.filename.endswith('.pdf'):
            filename = secure_filename(pdf_file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            pdf_file.save(filepath)
            from analysis import extract_text_from_pdf
            pdf_text = extract_text_from_pdf(filepath)
            os.remove(filepath) 
        
        from analysis import get_ai_second_opinion
        analysis_result = get_ai_second_opinion(past_history, current_rec, preferences, pdf_text)
        
        new_entry = MedicalCase(
            title=title, past_history=past_history, current_recommendation=current_rec,
            patient_preferences=preferences, ai_analysis=analysis_result, user_id=current_user.id
        )
        db.session.add(new_entry)
        db.session.commit()
        flash('AI Second Opinion Generated successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('new_case.html')

# UPDATED: We now fetch previous chat messages to display them
@app.route('/case/<int:case_id>')
@login_required
def view_case(case_id):
    case = MedicalCase.query.filter_by(id=case_id, user_id=current_user.id).first_or_404()
    messages = CaseMessage.query.filter_by(case_id=case.id).order_by(CaseMessage.timestamp.asc()).all()
    return render_template('view_case.html', case=case, messages=messages)

# NEW: Route to handle posting a new chat message
@app.route('/case/<int:case_id>/chat', methods=['POST'])
@login_required
def chat(case_id):
    case = MedicalCase.query.filter_by(id=case_id, user_id=current_user.id).first_or_404()
    user_text = request.form.get('message')
    
    if not user_text:
        return redirect(url_for('view_case', case_id=case.id))

    # 1. Save User's question to DB
    new_msg = CaseMessage(case_id=case.id, role='user', content=user_text)
    db.session.add(new_msg)
    db.session.commit()
    
    # 2. Get history & generate AI response
    messages = CaseMessage.query.filter_by(case_id=case.id).order_by(CaseMessage.timestamp.asc()).all()
    from analysis import get_followup_response
    ai_reply_html = get_followup_response(case, messages, user_text)
    
    # 3. Save AI's response to DB
    ai_msg = CaseMessage(case_id=case.id, role='ai', content=ai_reply_html)
    db.session.add(ai_msg)
    db.session.commit()
    
    # Redirect back to the case view, jumping down to the chat section
    return redirect(url_for('view_case', case_id=case.id) + '#chat-section')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)