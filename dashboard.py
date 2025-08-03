'''# from flask import Blueprint, render_template
# from config.database import init_supabase
# from routes.auth import token_required

# dashboard_bp = Blueprint('dashboard', __name__)
# supabase = init_supabase()

# @dashboard_bp.route('/', methods=['GET'])
# @token_required
# def dashboard(current_user):
#     user_result = supabase.table('users').select('username, full_name').eq('id', current_user['user_id']).execute()
#     stats = {'connections': 150, 'job_matches': 25, 'applications': 12}  # Mock data
#     jobs = [{'title': 'Senior Software Engineer', 'company': 'TechCorp Solutions', 'location': 'San Francisco, CA', 'salary': '$120k - $150k', 'posted_at': '2 days ago', 'skills': ['React', 'Node.js', 'AWS']}]
#     businesses = [{'name': 'TechConsult Pro', 'industry': 'Technology Consulting', 'owner': 'John Smith', 'batch_year': 2015, 'location': 'San Francisco, CA'}]
#     events = [{'date': '15 AUG', 'title': 'Annual Alumni Reunion 2025', 'description': 'Grand gathering at university campus'}]
#     return render_template('dashboard.html', user=user_result.data[0], stats=stats, jobs=jobs, businesses=businesses, events=events)
# '''
from flask import Blueprint, render_template
from .auth import token_required

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/', methods=['GET'])
@token_required
def dashboard(current_user):
    """Dashboard page"""
    return render_template('dashboard.html')

@dashboard_bp.route('/stats', methods=['GET'])
@token_required
def dashboard_stats(current_user):
    """Dashboard statistics"""
    return {'success': True, 'message': 'Dashboard stats endpoint'}