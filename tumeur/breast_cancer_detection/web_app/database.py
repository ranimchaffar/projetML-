"""
Modèle de base de données pour l'application
Utilise SQLAlchemy avec SQLite
"""

try:
    from flask_sqlalchemy import SQLAlchemy
    from flask_login import UserMixin
    from werkzeug.security import generate_password_hash, check_password_hash
    DB_PACKAGES_AVAILABLE = True
except ImportError:
    # Fallback si les packages ne sont pas installés
    DB_PACKAGES_AVAILABLE = False
    class SQLAlchemy:
        def __init__(self):
            pass
        def init_app(self, app):
            pass
        def create_all(self):
            pass
    class UserMixin:
        pass
    def generate_password_hash(password):
        return password
    def check_password_hash(hashed, password):
        return hashed == password

from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Modèle utilisateur (médecin ou patient)"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'doctor' ou 'patient'
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relations
    patient_records = db.relationship('PatientRecord', backref='user', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True)
    
    def set_password(self, password):
        """Hacher le mot de passe"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Vérifier le mot de passe"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class PatientRecord(db.Model):
    """Enregistrement de santé d'un patient"""
    __tablename__ = 'patient_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    record_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Données patient (JSON)
    patient_data = db.Column(db.JSON, nullable=False)
    
    # Évaluation des risques
    risk_score = db.Column(db.Float)
    risk_level = db.Column(db.String(20))  # Faible, Moyen, Élevé
    
    # Recommandations (JSON)
    recommendations = db.Column(db.JSON)
    
    # Métadonnées
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    def __repr__(self):
        return f'<PatientRecord {self.id} - User {self.user_id}>'

class MLPrediction(db.Model):
    """Prédictions ML pour les analyses"""
    __tablename__ = 'ml_predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    prediction_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Données d'entrée (30 features)
    input_features = db.Column(db.JSON, nullable=False)
    
    # Résultats
    model_name = db.Column(db.String(50))
    prediction = db.Column(db.Integer)  # 0 = Bénin, 1 = Malin
    confidence = db.Column(db.Float)
    probabilities = db.Column(db.JSON)
    
    # Métadonnées
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<MLPrediction {self.id} - {self.model_name}>'

class Notification(db.Model):
    """Notifications et rappels pour les utilisateurs"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50))  # 'reminder', 'alert', 'info', 'screening'
    priority = db.Column(db.String(20))  # 'low', 'medium', 'high'
    
    # Dates
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    scheduled_for = db.Column(db.DateTime)  # Pour les rappels futurs
    read_at = db.Column(db.DateTime)
    is_read = db.Column(db.Boolean, default=False)
    
    # Actions
    action_url = db.Column(db.String(500))
    action_text = db.Column(db.String(100))
    
    def mark_as_read(self):
        """Marquer la notification comme lue"""
        self.is_read = True
        self.read_at = datetime.utcnow()
    
    def __repr__(self):
        return f'<Notification {self.id} - {self.title}>'

class ScreeningSchedule(db.Model):
    """Calendrier de dépistage pour les patients"""
    __tablename__ = 'screening_schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    screening_type = db.Column(db.String(100))  # 'mammography', 'ultrasound', etc.
    frequency = db.Column(db.String(50))  # 'annuel', 'tous les 2 ans', etc.
    
    # Dates
    last_screening = db.Column(db.DateTime)
    next_screening = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Statut
    is_completed = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text)
    
    def __repr__(self):
        return f'<ScreeningSchedule {self.id} - {self.screening_type}>'

class ImprovementGoal(db.Model):
    """Objectifs d'amélioration pour les patients"""
    __tablename__ = 'improvement_goals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    goal_type = db.Column(db.String(100))  # 'weight_loss', 'exercise', 'diet', etc.
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    # Objectifs
    target_value = db.Column(db.Float)
    current_value = db.Column(db.Float)
    unit = db.Column(db.String(50))  # 'kg', 'minutes', 'portions', etc.
    
    # Dates
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    target_date = db.Column(db.DateTime, nullable=False)
    completed_at = db.Column(db.DateTime)
    
    # Statut
    is_completed = db.Column(db.Boolean, default=False)
    progress_percentage = db.Column(db.Float, default=0.0)
    
    def __repr__(self):
        return f'<ImprovementGoal {self.id} - {self.title}>'

def init_db(app):
    """Initialiser la base de données"""
    with app.app_context():
        db.create_all()
        print("[OK] Base de donnees initialisee")
        
        # Créer un utilisateur admin par défaut (si n'existe pas)
        # IMPORTANT: Changez ce mot de passe en production!
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            import os
            default_password = os.environ.get('ADMIN_PASSWORD', 'ChangeMe123!')
            admin = User(
                username='admin',
                email='admin@oncoassistant.com',
                role='doctor',
                first_name='Admin',
                last_name='User'
            )
            admin.set_password(default_password)
            db.session.add(admin)
            db.session.commit()
            print("[OK] Utilisateur admin cree (username: admin)")
            print("[WARNING] Changez le mot de passe admin via ADMIN_PASSWORD env var!")


