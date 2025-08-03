'''# from supabase import create_client, Client
# import os
# from dotenv import load_dotenv

# load_dotenv()

# def init_supabase() -> Client:
#     SUPABASE_URL = os.getenv('SUPABASE_URL')
#     SUPABASE_KEY = os.getenv('SUPABASE_KEY')
#     if not SUPABASE_URL or not SUPABASE_KEY:
#         raise Exception("SUPABASE_URL and SUPABASE_KEY must be set")
#     return create_client(SUPABASE_URL, SUPABASE_KEY)
'''
import os
import logging
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

def init_supabase():
    """Initialize and return Supabase client"""
    SUPABASE_URL = os.environ.get('SUPABASE_URL')
    SUPABASE_KEY = os.environ.get('SUPABASE_KEY')

    if not SUPABASE_URL or not SUPABASE_KEY:
        logger.error("SUPABASE_URL and SUPABASE_KEY environment variables must be set")
        raise ValueError("Missing Supabase configuration")

    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        return supabase
    except Exception as e:
        logger.error(f"Failed to initialize Supabase client: {str(e)}")
        raise e