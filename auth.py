'''# from flask import Blueprint, request, jsonify
# from config.database import init_supabase
# from werkzeug.security import check_password_hash
# from . import AuthManager

# auth_bp = Blueprint('auth', __name__)
# supabase = init_supabase()

# @auth_bp.route('/logout', methods=['POST'])
# def logout():
#     # Client-side token removal handled in auth.js
#     return jsonify({'success': True, 'message': 'Logged out successfully'}), 200
'''
from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import check_password_hash
from functools import wraps
import jwt
import datetime
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import logging

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)

class AuthManager:
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_username(username):
        """Validate username format and length"""
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        if len(username) > 30:
            return False, "Username must be less than 30 characters"
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        return True, "Valid username"

    @staticmethod
    def validate_password(password):
        """Validate password strength"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        return True, "Valid password"

    @staticmethod
    def generate_token(user_id, email):
        """Generate JWT token for user"""
        try:
            payload = {
                'user_id': user_id,
                'email': email,
                'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7),  # Token expires in 7 days
                'iat': datetime.datetime.utcnow()
            }
            token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
            return token
        except Exception as e:
            logger.error(f"Token generation error: {str(e)}")
            return None

    @staticmethod
    def verify_token(token):
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    @staticmethod
    def send_verification_email(email, verification_token):
        """Send verification email to user"""
        try:
            EMAIL_USER = os.environ.get('EMAIL_USER')
            EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD')
            BASE_URL = os.environ.get('BASE_URL', 'http://localhost:5000')
            
            if not EMAIL_USER or not EMAIL_PASSWORD:
                logger.warning("Email credentials not configured")
                return False

            msg = MIMEMultipart()
            msg['From'] = EMAIL_USER
            msg['To'] = email
            msg['Subject'] = "Verify Your Email Address"

            verification_url = f"{BASE_URL}/verify-email/{verification_token}"
            body = f"""
            <html>
            <body>
                <h2>Welcome! Please verify your email address</h2>
                <p>Thank you for registering. Please click the link below to verify your email address:</p>
                <p><a href="{verification_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px;">Verify Email</a></p>
                <p>Or copy and paste this URL into your browser:</p>
                <p>{verification_url}</p>
                <p>This link will expire in 24 hours.</p>
            </body>
            </html>
            """

            msg.attach(MIMEText(body, 'html'))

            server = smtplib.SMTP(os.environ.get('EMAIL_HOST', 'smtp.gmail.com'), 587)
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            text = msg.as_string()
            server.sendmail(EMAIL_USER, email, text)
            server.quit()

            logger.info(f"Verification email sent to {email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send verification email: {str(e)}")
            return False

    @staticmethod
    def send_password_reset_email(email, reset_token):
        """Send password reset email to user"""
        try:
            EMAIL_USER = os.environ.get('EMAIL_USER')
            EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD')
            BASE_URL = os.environ.get('BASE_URL', 'http://localhost:5000')
            
            if not EMAIL_USER or not EMAIL_PASSWORD:
                logger.warning("Email credentials not configured")
                return False

            msg = MIMEMultipart()
            msg['From'] = EMAIL_USER
            msg['To'] = email
            msg['Subject'] = "Password Reset Request"

            reset_url = f"{BASE_URL}/reset-password/{reset_token}"
            body = f"""
            <html>
            <body>
                <h2>Password Reset Request</h2>
                <p>You have requested to reset your password. Please click the link below to reset it:</p>
                <p><a href="{reset_url}" style="background-color: #FF6B6B; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px;">Reset Password</a></p>
                <p>Or copy and paste this URL into your browser:</p>
                <p>{reset_url}</p>
                <p>This link will expire in 1 hour.</p>
                <p>If you didn't request this, please ignore this email.</p>
            </body>
            </html>
            """

            msg.attach(MIMEText(body, 'html'))

            server = smtplib.SMTP(os.environ.get('EMAIL_HOST', 'smtp.gmail.com'), 587)
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            text = msg.as_string()
            server.sendmail(EMAIL_USER, email, text)
            server.quit()

            logger.info(f"Password reset email sent to {email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send password reset email: {str(e)}")
            return False

def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check for token in Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]  # Bearer <token>
            except IndexError:
                return jsonify({'success': False, 'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        
        try:
            current_user = AuthManager.verify_token(token)
            if current_user is None:
                return jsonify({'success': False, 'message': 'Token is invalid or expired'}), 401
        except Exception as e:
            logger.error(f"Token verification error: {str(e)}")
            return jsonify({'success': False, 'message': 'Token verification failed'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        # Import here to avoid circular imports
        from config.database import init_supabase
        
        try:
            supabase = init_supabase()
            user_result = supabase.table('users').select('is_admin').eq('id', current_user['user_id']).execute()
            
            if not user_result.data or not user_result.data[0]['is_admin']:
                return jsonify({'success': False, 'message': 'Admin privileges required'}), 403
                
        except Exception as e:
            logger.error(f"Admin check error: {str(e)}")
            return jsonify({'success': False, 'message': 'Authorization check failed'}), 500
        
        return f(current_user, *args, **kwargs)
    
    return decorated

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint - client-side token removal"""
    return jsonify({'success': True, 'message': 'Logged out successfully'}), 200

@auth_bp.route('/verify-token', methods=['POST'])
@token_required
def verify_token_endpoint(current_user):
    """Verify if token is still valid"""
    return jsonify({
        'success': True, 
        'message': 'Token is valid',
        'user_id': current_user['user_id'],
        'email': current_user['email']
    }), 200