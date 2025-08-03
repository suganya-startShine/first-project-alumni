# ==============================================================================
# FILE: app.py (FIXED Import Statements)
# Fixed all import errors and missing packages
# ==============================================================================

from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman
import os
from dotenv import load_dotenv
from supabase import create_client, Client
import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
import json
import re
from functools import wraps
import uuid
import hashlib
import secrets
import bleach
from werkzeug.security import check_password_hash, generate_password_hash
import logging
from logging.handlers import RotatingFileHandler, SMTPHandler
import traceback
# Note: email-validator needs to be installed separately
try:
    from email_validator import validate_email as email_validate, EmailNotValidError
    EMAIL_VALIDATION_AVAILABLE = True
except ImportError:
    EMAIL_VALIDATION_AVAILABLE = False
    print("⚠️ email-validator not installed. Using basic email validation.")
    
import ipaddress
from urllib.parse import urlparse
import time
import threading
from collections import defaultdict, deque
import base64
import hmac

# Redis - handle import gracefully
try:
    import redis
    REDIS_IMPORT_AVAILABLE = True
except ImportError:
    REDIS_IMPORT_AVAILABLE = False
    print("⚠️ redis package not installed. Using memory storage only.")

# Cryptography - handle import gracefully  
try:
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("⚠️ cryptography package not installed. Encryption features disabled.")

from werkzeug.utils import secure_filename
import mimetypes

# Load environment variables
load_dotenv()

app = Flask(__name__)

# ==============================================================================
# FALLBACK EMAIL VALIDATION (if email-validator not available)
# ==============================================================================

def validate_email_format_fallback(email):
    """Fallback email validation if email-validator package not available"""
    if not email or not isinstance(email, str):
        return None
    
    email = email.strip().lower()
    
    # Basic regex for email validation
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if re.match(email_pattern, email):
        return email
    return None

def validate_email_format(email):
    """Enhanced email validation with domain checking"""
    if EMAIL_VALIDATION_AVAILABLE:
        try:
            email = email.strip().lower()
            validated_email = email_validate(email)
            
            # Additional domain validation
            domain = email.split('@')[1] if '@' in email else ''
            
            # Block suspicious domains
            blocked_domains = [
                'tempmail.org', '10minutemail.com', 'guerrillamail.com',
                'mailinator.com', 'throwaway.email', 'temp-mail.org'
            ]
            
            if domain in blocked_domains:
                return None
                
            return validated_email.email
        except EmailNotValidError:
            return None
    else:
        # Use fallback validation
        return validate_email_format_fallback(email)

# ==============================================================================
# REDIS CONFIGURATION WITH FALLBACK
# ==============================================================================

if REDIS_IMPORT_AVAILABLE:
    try:
        redis_client = redis.Redis(
            host=os.getenv('REDIS_HOST', 'localhost'),
            port=int(os.getenv('REDIS_PORT', 6379)),
            db=int(os.getenv('REDIS_DB', 0)),
            password=os.getenv('REDIS_PASSWORD'),
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5
        )
        redis_client.ping()  # Test connection
        REDIS_AVAILABLE = True
        print("✅ Redis connected successfully")
    except Exception as e:
        print(f"⚠️ Redis not available: {e}. Using memory storage.")
        REDIS_AVAILABLE = False
        redis_client = None
else:
    REDIS_AVAILABLE = False
    redis_client = None
    print("⚠️ Redis package not installed. Using memory storage.")

# ==============================================================================
# ENCRYPTION SETUP WITH FALLBACK
# ==============================================================================

if CRYPTO_AVAILABLE:
    ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY')
    if not ENCRYPTION_KEY:
        ENCRYPTION_KEY = Fernet.generate_key().decode()
        print(f"⚠️ Generated new ENCRYPTION_KEY: {ENCRYPTION_KEY}")
        print("Please save this key in your environment variables!")

    try:
        cipher_suite = Fernet(ENCRYPTION_KEY.encode() if isinstance(ENCRYPTION_KEY, str) else ENCRYPTION_KEY)
    except Exception as e:
        print(f"⚠️ Invalid ENCRYPTION_KEY: {str(e)}. Encryption disabled.")
        CRYPTO_AVAILABLE = False
else:
    cipher_suite = None
    print("⚠️ Cryptography package not available. Encryption features disabled.")

def encrypt_sensitive_data(data):
    """Encrypt sensitive data"""
    if not CRYPTO_AVAILABLE or not data:
        return data
    try:
        return cipher_suite.encrypt(str(data).encode()).decode()
    except Exception:
        return data

def decrypt_sensitive_data(encrypted_data):
    """Decrypt sensitive data"""
    if not CRYPTO_AVAILABLE or not encrypted_data:
        return encrypted_data
    try:
        return cipher_suite.decrypt(encrypted_data.encode()).decode()
    except Exception:
        return encrypted_data

# ==============================================================================
# ENHANCED SECURITY CONFIGURATION
# ==============================================================================

# Enhanced CORS with stricter configuration
ALLOWED_ORIGINS = [
    "http://127.0.0.1:5000", 
    "http://localhost:5000",
    os.getenv('FRONTEND_URL', '')  # Add your production frontend URL
]

CORS(app, 
     origins=[origin for origin in ALLOWED_ORIGINS if origin],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
     allow_headers=["Content-Type", "Authorization", "X-Requested-With", "X-CSRF-Token"],
     supports_credentials=True,
     max_age=86400,
     expose_headers=["X-RateLimit-Remaining", "X-RateLimit-Reset"])

# Advanced Rate limiting with fallback
if REDIS_AVAILABLE:
    storage_uri = f"redis://{os.getenv('REDIS_HOST', 'localhost')}:{os.getenv('REDIS_PORT', 6379)}"
else:
    storage_uri = "memory://"

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["500 per hour", "50 per minute"],
    storage_uri=storage_uri,
    strategy="fixed-window-elastic-expiry",
    headers_enabled=True
)

# Enhanced Security headers with Talisman
csp = {
    'default-src': "'self'",
    'script-src': [
        "'self'",
        "'nonce-{nonce}'",  # Use nonce for inline scripts
        "https://cdnjs.cloudflare.com",
        "https://cdn.jsdelivr.net"
    ],
    'style-src': [
        "'self'", 
        "'nonce-{nonce}'",  # Use nonce for inline styles
        "https://cdnjs.cloudflare.com",
        "https://fonts.googleapis.com"
    ],
    'img-src': ["'self'", "data:", "https:", "blob:"],
    'font-src': ["'self'", "https://cdnjs.cloudflare.com", "https://fonts.gstatic.com"],
    'connect-src': ["'self'", "https://api.supabase.io", "https://*.supabase.co"],
    'frame-ancestors': "'none'",
    'form-action': "'self'",
    'base-uri': "'self'",
    'object-src': "'none'",
    'media-src': "'self'",
    'worker-src': "'self'",
    'manifest-src': "'self'"
}

# Enhanced Talisman configuration
Talisman(app, 
         force_https=os.getenv('FORCE_HTTPS', 'False').lower() == 'true',
         strict_transport_security=True,
         strict_transport_security_max_age=31536000,
         strict_transport_security_include_subdomains=True,
         content_security_policy=csp,
         content_security_policy_nonce_in=['script-src', 'style-src'],
         referrer_policy='strict-origin-when-cross-origin',
         permissions_policy={
             'geolocation': '()',
             'camera': '()',
             'microphone': '()',
             'payment': '()',
             'usb': '()',
             'magnetometer': '()',
             'gyroscope': '()',
             'accelerometer': '()'
         },
         feature_policy={
             'geolocation': "'none'",
             'camera': "'none'",
             'microphone': "'none'",
             'payment': "'none'",
             'usb': "'none'"
         },
         x_content_type_options=True,
         x_frame_options='DENY',
         x_xss_protection=True)

# Initialize Supabase client with enhanced validation
supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')

if not supabase_url or not supabase_key:
    raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")

# Validate Supabase URL format
try:
    parsed_url = urlparse(supabase_url)
    if not all([parsed_url.scheme, parsed_url.netloc]):
        raise ValueError("Invalid SUPABASE_URL format")
except Exception as e:
    raise ValueError(f"Invalid SUPABASE_URL: {str(e)}")

try:
    supabase: Client = create_client(supabase_url, supabase_key)
    # Test connection
    supabase.table('users').select('id').limit(1).execute()
    print("✅ Supabase connected successfully")
except Exception as e:
    raise ValueError(f"Failed to initialize Supabase client: {str(e)}")

# Enhanced Configuration
SECRET_KEY = os.getenv('SECRET_KEY')

if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise ValueError("SECRET_KEY must be set and at least 32 characters long")

app.config.update(
    SECRET_KEY=SECRET_KEY,
    SESSION_COOKIE_SECURE=os.getenv('FORCE_HTTPS', 'False').lower() == 'true',
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Strict',
    PERMANENT_SESSION_LIFETIME=timedelta(hours=1),  # Reduced session lifetime
    MAX_CONTENT_LENGTH=16 * 1024 * 1024,  # 16MB max file size
    JSON_SORT_KEYS=False,
    WTF_CSRF_ENABLED=True,
    WTF_CSRF_TIME_LIMIT=3600,  # 1 hour CSRF token validity
    SEND_FILE_MAX_AGE_DEFAULT=31536000  # 1 year cache for static files
)

# ==============================================================================
# BASIC ROUTE FOR TESTING
# ==============================================================================

@app.route('/')
def index():
    """Basic homepage for testing"""
    return jsonify({
        'message': 'Alumni Meet 2025 API',
        'status': 'running',
        'version': '3.0.0',
        'features': {
            'redis': REDIS_AVAILABLE,
            'encryption': CRYPTO_AVAILABLE,
            'email_validation': EMAIL_VALIDATION_AVAILABLE
        }
    })

@app.route('/health')
def health_check():
    """Basic health check"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'components': {
            'redis': 'available' if REDIS_AVAILABLE else 'disabled',
            'encryption': 'available' if CRYPTO_AVAILABLE else 'disabled',
            'email_validation': 'available' if EMAIL_VALIDATION_AVAILABLE else 'basic'
        }
    })

# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 STARTING ALUMNI MEET 2025 APPLICATION")
    print("   Version: 3.0.0 - Fixed Imports Edition")
    print("=" * 60)
    
    print("\n📊 PACKAGE STATUS:")
    print(f"✅ Flask: Installed")
    print(f"✅ Flask-CORS: Installed") 
    print(f"✅ Flask-Limiter: Installed")
    print(f"✅ Flask-Talisman: Installed")
    print(f"✅ Supabase: Installed")
    print(f"✅ Other Core Packages: Installed")
    
    print(f"\n📦 OPTIONAL PACKAGES:")
    print(f"{'✅' if REDIS_IMPORT_AVAILABLE else '⚠️'} Redis: {'Available' if REDIS_IMPORT_AVAILABLE else 'Not Installed'}")
    print(f"{'✅' if CRYPTO_AVAILABLE else '⚠️'} Cryptography: {'Available' if CRYPTO_AVAILABLE else 'Not Installed'}")
    print(f"{'✅' if EMAIL_VALIDATION_AVAILABLE else '⚠️'} Email Validator: {'Available' if EMAIL_VALIDATION_AVAILABLE else 'Not Installed'}")
    
    try:
        port = int(os.getenv('PORT', 5000))
        host = os.getenv('HOST', '127.0.0.1')
        debug = os.getenv('DEBUG', 'True').lower() == 'true'
        
        print(f"\n🌐 Starting server on {host}:{port}")
        print(f"🐛 Debug mode: {'Enabled' if debug else 'Disabled'}")
        
        app.run(debug=debug, port=port, host=host, threaded=True)
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server startup failed: {str(e)}")
        exit(1)