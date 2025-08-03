'''# from flask import Blueprint, jsonify
# from config.database import init_supabase
# from routes.auth import token_required

# events_bp = Blueprint('events', __name__)
# supabase = init_supabase()

# @events_bp.route('/', methods=['GET'])
# @token_required
# def get_events(current_user):
#     result = supabase.table('events').select('*').execute()
#     return jsonify({'success': True, 'events': result.data}), 200 '''

from flask import Blueprint, jsonify
from .auth import token_required

events_bp = Blueprint('events', __name__)

@events_bp.route('/', methods=['GET'])
def get_events():
    """Get all events"""
    return jsonify({'success': True, 'events': [], 'message': 'Events endpoint'})

@events_bp.route('/', methods=['POST'])
@token_required
def create_event(current_user):
    """Create a new event"""
    return jsonify({'success': True, 'message': 'Event creation endpoint'})