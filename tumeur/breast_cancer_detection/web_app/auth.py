"""
Système d'authentification utilisateur
Gère la connexion, déconnexion et la gestion des sessions
"""

from flask import session, request, jsonify
from functools import wraps
from datetime import datetime

try:
    from flask_login import LoginManager, login_user, logout_user, login_required, current_user
    from database import db, User
    AUTH_PACKAGES_AVAILABLE = True
except ImportError:
    AUTH_PACKAGES_AVAILABLE = False
    class LoginManager:
        def __init__(self):
            pass
        def init_app(self, app):
            pass
        def user_loader(self, func):
            pass
        login_view = None
        login_message = None
    def login_user(user, remember=False):
        return True
    def logout_user():
        pass
    def login_required(f):
        return f
    class current_user:
        is_authenticated = False
        id = None
    class User:
        pass
    db = None

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'

@login_manager.user_loader
def load_user(user_id):
    """Charger un utilisateur depuis la session"""
    return User.query.get(int(user_id))

def init_auth(app):
    """Initialiser le système d'authentification"""
    if AUTH_PACKAGES_AVAILABLE:
        login_manager.init_app(app)
        return login_manager
    return None

def require_role(role):
    """Décorateur pour vérifier le rôle de l'utilisateur"""
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if current_user.role != role:
                return jsonify({'error': 'Accès non autorisé'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def login_user_api(username, password):
    """API de connexion"""
    if not AUTH_PACKAGES_AVAILABLE:
        return {'success': False, 'error': 'Système d\'authentification non disponible'}
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.check_password(password):
        if not user.is_active:
            return {'success': False, 'error': 'Compte désactivé'}
        
        # Mettre à jour la dernière connexion
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        if AUTH_PACKAGES_AVAILABLE:
            login_user(user, remember=True)
        
        return {
            'success': True,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }
    else:
        return {'success': False, 'error': 'Nom d\'utilisateur ou mot de passe incorrect'}

def register_user(username, email, password, role='patient', **kwargs):
    """Créer un nouvel utilisateur"""
    if not AUTH_PACKAGES_AVAILABLE:
        return {'success': False, 'error': 'Système d\'authentification non disponible'}
    
    # Vérifier si l'utilisateur existe déjà
    if User.query.filter_by(username=username).first():
        return {'success': False, 'error': 'Ce nom d\'utilisateur existe déjà'}
    
    if User.query.filter_by(email=email).first():
        return {'success': False, 'error': 'Cet email est déjà utilisé'}
    
    # Créer le nouvel utilisateur
    user = User(
        username=username,
        email=email,
        role=role,
        first_name=kwargs.get('first_name'),
        last_name=kwargs.get('last_name'),
        phone=kwargs.get('phone')
    )
    user.set_password(password)
    
    try:
        db.session.add(user)
        db.session.commit()
        return {'success': True, 'user_id': user.id}
    except Exception as e:
        db.session.rollback()
        return {'success': False, 'error': str(e)}

def get_current_user_info():
    """Obtenir les informations de l'utilisateur actuel"""
    if AUTH_PACKAGES_AVAILABLE and current_user.is_authenticated:
        return {
            'id': current_user.id,
            'username': current_user.username,
            'email': current_user.email,
            'role': current_user.role,
            'first_name': current_user.first_name,
            'last_name': current_user.last_name
        }
    return None


