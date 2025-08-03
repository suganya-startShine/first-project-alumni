# ==============================================================================
# FILE: app.py (Main Flask Application)
# Alumni Meet 2025 - Complete Profile Management System
# ==============================================================================

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import os
from dotenv import load_dotenv
from supabase import create_client, Client
import bcrypt
import jwt
from datetime import datetime, timedelta
import json
import re
from functools import wraps

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app, origins=["http://127.0.0.1:5000", "http://localhost:5000"])

# Initialize Supabase client
supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')
supabase: Client = create_client(supabase_url, supabase_key)

# Configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'alumni-meet-2025-secret-key-change-in-production')
app.config['SECRET_KEY'] = SECRET_KEY

# ==============================================================================
# UTILITY FUNCTIONS
# ==============================================================================

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def token_required(f):
    """Decorator to require JWT token for protected routes"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            current_user_id = data['user_id']
            
            # Get current user data
            user_result = supabase.table('users').select('*').eq('id', current_user_id).execute()
            if not user_result.data:
                return jsonify({'success': False, 'message': 'User not found'}), 401
            
            current_user = user_result.data[0]
        except Exception as e:
            return jsonify({'success': False, 'message': 'Token is invalid'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

# ==============================================================================
# MAIN ROUTES
# ==============================================================================

@app.route('/')
def index():
    """Main homepage"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page (protected)"""
    return render_template('dashboard.html')

# ==============================================================================
# AUTHENTICATION ROUTES
# ==============================================================================

@app.route('/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Extract and validate data
        username = data.get('username', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        batch = data.get('batch')
        chapter = data.get('chapter', '').strip()
        position = data.get('position', '').strip()
        company = data.get('company', '').strip()
        industry = data.get('industry', '').strip()

        # Validation
        if not all([username, email, password, chapter, position, company, industry]):
            return jsonify({
                'success': False,
                'message': 'All fields are required'
            }), 400
        
        if not validate_email(email):
            return jsonify({
                'success': False,
                'message': 'Please enter a valid email address'
            }), 400
        
        if len(password) < 8:
            return jsonify({
                'success': False,
                'message': 'Password must be at least 8 characters long'
            }), 400
        
        # Validate batch year
        if batch:
            try:
                batch = int(batch)
                current_year = datetime.now().year
                if batch < 1950 or batch > current_year:
                    return jsonify({
                        'success': False,
                        'message': f'Graduation year must be between 1950 and {current_year}'
                    }), 400
            except (ValueError, TypeError):
                return jsonify({
                    'success': False,
                    'message': 'Graduation year must be a valid number'
                }), 400
        
        # Check if user already exists
        existing_user = supabase.table('users').select('email').eq('email', email).execute()
        if existing_user.data:
            return jsonify({
                'success': False,
                'message': 'An account with this email already exists'
            }), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Prepare user data
        user_data = {
            'username': username,
            'email': email,
            'password_hash': hashed_password,
            'batch': batch,
            'chapter': chapter,
            'position': position,
            'company': company,
            'industry': industry,
            'is_verified': False,
            'is_admin': False,
            'profile_completed': True,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        # Insert user
        result = supabase.table('users').insert(user_data).execute()
        
        if result.data:
            return jsonify({
                'success': True,
                'message': 'Registration successful! You can now login.',
                'user_id': result.data[0]['id']
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to create account'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'An unexpected error occurred'
        }), 500

@app.route('/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        email_or_username = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email_or_username or not password:
            return jsonify({
                'success': False,
                'message': 'Please fill in all fields'
            }), 400
        
        # Find user by email
        user_result = supabase.table('users').select('*').eq('email', email_or_username).execute()
        
        if not user_result.data:
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        user = user_result.data[0]
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        # Generate JWT token
        token_payload = {
            'user_id': user['id'],
            'email': user['email'],
            'exp': datetime.utcnow() + timedelta(hours=24)
        }
        
        token = jwt.encode(token_payload, SECRET_KEY, algorithm='HS256')
        
        return jsonify({
            'success': True,
            'message': 'Login successful!',
            'token': token,
            'user': {
                'id': user['id'],
                'email': user['email'],
                'username': user['username'],
                'batch': user.get('batch'),
                'chapter': user.get('chapter'),
                'position': user.get('position'),
                'company': user.get('company'),
                'industry': user.get('industry'),
                'phone': user.get('phone'),
                'bio': user.get('bio'),
                'location': user.get('location')
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Login failed'
        }), 500

# ==============================================================================
# PROFILE MANAGEMENT ROUTES
# ==============================================================================

@app.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """Get user profile"""
    try:
        return jsonify({
            'success': True,
            'user': {
                'id': current_user['id'],
                'username': current_user['username'],
                'email': current_user['email'],
                'batch': current_user.get('batch'),
                'chapter': current_user.get('chapter'),
                'position': current_user.get('position'),
                'company': current_user.get('company'),
                'industry': current_user.get('industry'),
                'phone': current_user.get('phone'),
                'bio': current_user.get('bio'),
                'location': current_user.get('location'),
                'created_at': current_user.get('created_at'),
                'updated_at': current_user.get('updated_at')
            }
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch profile'
        }), 500

@app.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """Update user profile"""
    try:
        data = request.get_json()
        
        # Fields that can be updated
        updatable_fields = {
            'username': data.get('username', current_user['username']),
            'position': data.get('position', current_user.get('position')),
            'company': data.get('company', current_user.get('company')),
            'industry': data.get('industry', current_user.get('industry')),
            'phone': data.get('phone', current_user.get('phone')),
            'bio': data.get('bio', current_user.get('bio')),
            'location': data.get('location', current_user.get('location')),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        # Validate required fields
        if not updatable_fields['username']:
            return jsonify({
                'success': False,
                'message': 'Username is required'
            }), 400
        
        # Update user in database
        result = supabase.table('users').update(updatable_fields).eq('id', current_user['id']).execute()
        
        if result.data:
            return jsonify({
                'success': True,
                'message': 'Profile updated successfully',
                'user': result.data[0]
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to update profile'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to update profile'
        }), 500

# ==============================================================================
# ALUMNI NETWORK ROUTES
# ==============================================================================

@app.route('/alumni', methods=['GET'])
@token_required
def get_alumni(current_user):
    """Get alumni list with optional filters"""
    try:
        # Get query parameters
        batch = request.args.get('batch')
        industry = request.args.get('industry')
        search = request.args.get('search', '').strip()
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        
        # Build query
        query = supabase.table('users').select('id, username, email, batch, chapter, position, company, industry, location')
        
        # Apply filters
        if batch:
            query = query.eq('batch', int(batch))
        if industry:
            query = query.eq('industry', industry)
        if search:
            query = query.or_(f'username.ilike.%{search}%,company.ilike.%{search}%,position.ilike.%{search}%')
        
        # Add pagination
        query = query.range(offset, offset + limit - 1)
        
        result = query.execute()
        
        return jsonify({
            'success': True,
            'alumni': result.data or [],
            'count': len(result.data) if result.data else 0
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch alumni'
        }), 500

# ==============================================================================
# JOB PORTAL ROUTES
# ==============================================================================

@app.route('/jobs', methods=['GET'])
@token_required
def get_jobs(current_user):
    """Get job listings"""
    try:
        location = request.args.get('location')
        salary = request.args.get('salary')
        search = request.args.get('search', '').strip()
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        
        # Mock job data for now - replace with real database query
        jobs = [
            {
                'id': '1',
                'title': 'Senior Software Engineer',
                'company': 'TechCorp Solutions',
                'location': 'San-Francisco, CA',
                'salary': '$120k - $150k',
                'posted_at': '2024-01-15',
                'skills': ['React', 'Node.js', 'AWS'],
                'posted_by': 'Alumni-Network',
                'description': 'Join our team as a Senior Software Engineer working on cutting-edge projects.'
            },
            {
                'id': '2',
                'title': 'Product Manager',
                'company': 'Innovation Labs',
                'location': 'New-York, NY',
                'salary': '$100k - $130k',
                'posted_at': '2024-01-14',
                'skills': ['Product Strategy', 'Analytics', 'Leadership'],
                'posted_by': 'Alumni Network',
                'description': 'Lead product development initiatives in a fast-paced environment.'
            },
            {
                'id': '3',
                'title': 'Data Scientist',
                'company': 'Analytics Pro',
                'location': 'Remote',
                'salary': '$90k - $120k',
                'posted_at': '2024-01-13',
                'skills': ['Python', 'Machine Learning', 'SQL'],
                'posted_by': 'Alumni Network',
                'description': 'Apply advanced analytics to solve complex business problems.'
            }
        ]
        
        # Apply filters
        filtered_jobs = jobs
        if location and location != 'all':
            filtered_jobs = [job for job in filtered_jobs if location.lower() in job['location'].lower()]
        if search:
            filtered_jobs = [job for job in filtered_jobs if 
                           search.lower() in job['title'].lower() or 
                           search.lower() in job['company'].lower() or
                           any(search.lower() in skill.lower() for skill in job['skills'])]
        
        return jsonify({
            'success': True,
            'jobs': filtered_jobs,
            'count': len(filtered_jobs)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch jobs'
        }), 500

@app.route('/jobs', methods=['POST'])
@token_required
def create_job(current_user):
    """Create a new job posting"""
    try:
        data = request.get_json()
        
        job_data = {
            'title': data.get('title'),
            'company': data.get('company'),
            'location': data.get('location'),
            'salary': data.get('salary'),
            'description': data.get('description'),
            'skills': data.get('skills', []),
            'posted_by': current_user['id'],
            'posted_at': datetime.utcnow().isoformat()
        }
        
        # Validate required fields
        if not all([job_data['title'], job_data['company'], job_data['location']]):
            return jsonify({
                'success': False,
                'message': 'Title, company, and location are required'
            }), 400
        
        result = supabase.table('jobs').insert(job_data).execute()
        
        if result.data:
            return jsonify({
                'success': True,
                'message': 'Job posted successfully',
                'job': result.data[0]
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to create job posting'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to create job posting'
        }), 500

# ==============================================================================
# BUSINESS DIRECTORY ROUTES
# ==============================================================================

@app.route('/businesses', methods=['GET'])
@token_required
def get_businesses(current_user):
    """Get business directory"""
    try:
        industry = request.args.get('industry')
        location = request.args.get('location')
        search = request.args.get('search', '').strip()
        
        # Mock business data - replace with real database query
        businesses = [
            {
                'id': '1',
                'name': 'TechConsult Pro',
                'industry': 'Technology Consulting',
                'owner_id': '123',
                'owner_name': 'John Smith',
                'batch_year': 2015,
                'location': 'San Francisco, CA',
                'description': 'Professional technology consulting services for startups and enterprises.',
                'website': 'https://techconsultpro.com',
                'email': 'contact@techconsultpro.com'
            },
            {
                'id': '2',
                'name': 'Creative Design Studio',
                'industry': 'Design & Marketing',
                'owner_id': '124',
                'owner_name': 'Sarah Johnson',
                'batch_year': 2018,
                'location': 'New York, NY',
                'description': 'Full-service design agency specializing in brand identity and digital marketing.',
                'website': 'https://creativedesignstudio.com',
                'email': 'hello@creativedesignstudio.com'
            }
        ]
        
        # Apply filters
        filtered_businesses = businesses
        if industry and industry != 'all':
            filtered_businesses = [b for b in filtered_businesses if industry.lower() in b['industry'].lower()]
        if location and location != 'all':
            filtered_businesses = [b for b in filtered_businesses if location.lower() in b['location'].lower()]
        if search:
            filtered_businesses = [b for b in filtered_businesses if 
                                 search.lower() in b['name'].lower() or 
                                 search.lower() in b['description'].lower()]
        
        return jsonify({
            'success': True,
            'businesses': filtered_businesses,
            'count': len(filtered_businesses)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch businesses'
        }), 500

@app.route('/businesses', methods=['POST'])
@token_required
def create_business(current_user):
    """Create a new business listing"""
    try:
        data = request.get_json()
        
        business_data = {
            'name': data.get('name'),
            'industry': data.get('industry'),
            'location': data.get('location'),
            'description': data.get('description'),
            'website': data.get('website'),
            'owner_id': current_user['id'],
            'owner_name': current_user['username'],
            'batch_year': current_user.get('batch'),
            'created_at': datetime.utcnow().isoformat()
        }
        
        if not all([business_data['name'], business_data['industry'], business_data['location']]):
            return jsonify({
                'success': False,
                'message': 'Name, industry, and location are required'
            }), 400
        
        result = supabase.table('businesses').insert(business_data).execute()
        
        if result.data:
            return jsonify({
                'success': True,
                'message': 'Business listed successfully',
                'business': result.data[0]
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to create business listing'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to create business listing'
        }), 500

# ==============================================================================
# EVENTS ROUTES
# ==============================================================================

@app.route('/events', methods=['GET'])
@token_required
def get_events(current_user):
    """Get events list"""
    try:
        # Mock events data - replace with real database query
        events = [
            {
                'id': '1',
                'title': 'Annual Alumni Reunion 2025',
                'description': 'Grand gathering at university campus with networking sessions, panel discussions, and entertainment.',
                'date': '2025-08-15',
                'location': 'University Campus, Main Auditorium',
                'created_at': '2024-01-01',
                'type': 'reunion'
            },
            {
                'id': '2',
                'title': 'Tech Career Workshop',
                'description': 'Interactive workshop on latest technology trends and career opportunities in tech.',
                'date': '2025-02-20',
                'location': 'Silicon Valley Conference Center',
                'created_at': '2024-01-05',
                'type': 'workshop'
            },
            {
                'id': '3',
                'title': 'Entrepreneurship Meetup',
                'description': 'Connect with fellow alumni entrepreneurs and share business insights.',
                'date': '2025-03-10',
                'location': 'Innovation Hub, Downtown',
                'created_at': '2024-01-10',
                'type': 'meetup'
            }
        ]
        
        return jsonify({
            'success': True,
            'events': events,
            'count': len(events)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch events'
        }), 500

@app.route('/events', methods=['POST'])
@token_required
def create_event(current_user):
    """Create a new event"""
    try:
        data = request.get_json()
        
        event_data = {
            'title': data.get('title'),
            'description': data.get('description'),
            'date': data.get('date'),
            'location': data.get('location'),
            'type': data.get('type', 'general'),
            'created_by': current_user['id'],
            'created_at': datetime.utcnow().isoformat()
        }
        
        if not all([event_data['title'], event_data['date'], event_data['location']]):
            return jsonify({
                'success': False,
                'message': 'Title, date, and location are required'
            }), 400
        
        result = supabase.table('events').insert(event_data).execute()
        
        if result.data:
            return jsonify({
                'success': True,
                'message': 'Event created successfully',
                'event': result.data[0]
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to create event'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to create event'
        }), 500

# ==============================================================================
# DASHBOARD ROUTES
# ==============================================================================

@app.route('/dashboard/stats', methods=['GET'])
@token_required
def get_dashboard_stats(current_user):
    """Get dashboard statistics"""
    try:
        # Get actual user count from database
        users_result = supabase.table('users').select('id', count='exact').execute()
        user_count = len(users_result.data) if users_result.data else 0
        
        # Mock data for other stats - replace with real queries
        stats = {
            'total_alumni': user_count,
            'total_jobs': 25,
            'total_businesses': 12,
            'total_events': 8,
            'user_connections': 150,
            'job_matches': 25,
            'applications': 12,
            'recent_registrations': 5,
            'active_chapters': 8
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch dashboard stats'
        }), 500

# ==============================================================================
# CHAPTERS ROUTES
# ==============================================================================

@app.route('/chapters', methods=['GET'])
@token_required
def get_chapters(current_user):
    """Get alumni chapters"""
    try:
        # Mock chapters data
        chapters = [
            {
                'id': '1',
                'name': 'USA East Coast',
                'location': 'New York, NY',
                'members': 1250,
                'events': 15,
                'businesses': 45,
                'description': 'Alumni chapter covering the East Coast of United States'
            },
            {
                'id': '2',
                'name': 'USA West Coast',
                'location': 'San Francisco, CA',
                'members': 980,
                'events': 12,
                'businesses': 67,
                'description': 'Alumni chapter covering the West Coast of United States'
            },
            {
                'id': '3',
                'name': 'UK - London',
                'location': 'London, UK',
                'members': 450,
                'events': 8,
                'businesses': 23,
                'description': 'Alumni chapter for United Kingdom based members'
            },
            {
                'id': '4',
                'name': 'India - Mumbai',
                'location': 'Mumbai, India',
                'members': 750,
                'events': 18,
                'businesses': 34,
                'description': 'Alumni chapter for Mumbai and surrounding regions'
            }
        ]
        
        return jsonify({
            'success': True,
            'chapters': chapters,
            'count': len(chapters)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to fetch chapters'
        }), 500

# ==============================================================================
# DEBUG AND UTILITY ROUTES
# ==============================================================================

@app.route('/test-db', methods=['GET'])
def test_db():
    """Test database connection"""
    try:
        result = supabase.table('users').select('id').limit(1).execute()
        return jsonify({
            'success': True,
            'message': 'Database connection successful',
            'connection_status': 'Connected to Supabase',
            'table_accessible': True
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Database connection failed: {str(e)}',
            'connection_status': 'Failed'
        }), 500

@app.route('/users', methods=['GET'])
def get_users():
    """Get all users (debug route)"""
    try:
        result = supabase.table('users').select('id, username, email, batch, chapter, position, company, industry, created_at').execute()
        users = result.data if result.data else []
        
        return jsonify({
            'success': True,
            'users': users,
            'count': len(users)
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching users: {str(e)}'
        }), 500

# ==============================================================================
# ERROR HANDLERS
# ==============================================================================

@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'message': 'API endpoint not found',
            'error_code': 404
        }), 404
    return render_template('error.html', error_code=404, error_message="Page not found"), 404

@app.errorhandler(500)
def internal_error(error):
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'message': 'Internal server error',
            'error_code': 500
        }), 500
    return render_template('error.html', error_code=500, error_message="Internal server error"), 500

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'success': False,
        'message': 'Method not allowed',
        'error_code': 405
    }), 405

# ==============================================================================
# MAIN APPLICATION STARTUP
# ==============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 STARTING ALUMNI MEET 2025 FLASK SERVER")
    print("=" * 60)
    print(f"📡 Supabase URL: {'✅ Connected' if supabase_url else '❌ Missing'}")
    print(f"🔑 Supabase Key: {'✅ Set' if supabase_key else '❌ Missing'}")
    print(f"🔐 Secret Key: {'✅ Set' if SECRET_KEY else '❌ Missing'}")
    print("")
    print("📋 Available Routes:")
    print("   🏠 Main Site: http://127.0.0.1:5000")
    print("   📊 Dashboard: http://127.0.0.1:5000/dashboard")
    print("   🧪 Test DB: http://127.0.0.1:5000/test-db")
    print("   👥 View Users: http://127.0.0.1:5000/users")
    print("")
    print("🔐 Authentication:")
    print("   📝 Register: POST http://127.0.0.1:5000/auth/register")
    print("   🔐 Login: POST http://127.0.0.1:5000/auth/login")
    print("")
    print("👤 Profile Management:")  
    print("   👤 Profile: GET/PUT http://127.0.0.1:5000/profile")
    print("")
    print("🌐 Main Features:")
    print("   👥 Alumni: GET http://127.0.0.1:5000/alumni")
    print("   💼 Jobs: GET/POST http://127.0.0.1:5000/jobs")
    print("   🏢 Business: GET/POST http://127.0.0.1:5000/businesses")
    print("   📅 Events: GET/POST http://127.0.0.1:5000/events")
    print("   🏛️ Chapters: GET http://127.0.0.1:5000/chapters")
    print("   📊 Stats: GET http://127.0.0.1:5000/dashboard/stats")
    print("=" * 60)
    app.run(debug=False, port=5000, host='127.0.0.1')