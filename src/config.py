"""
═══════════════════════════════════════════════════════════════
APPLICATION CONFIGURATION
Manages database connection (SQLite vs Supabase)
═══════════════════════════════════════════════════════════════
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
USE_SUPABASE = os.getenv("USE_SUPABASE", "true").lower() == "true"
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")

# Supabase credentials
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

# Gemini AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyCUAmj0MLm9jfgWIJhxfcToKkdL6sH2n6M")

# Local storage
LOCAL_STORAGE_PATH = os.getenv("LOCAL_STORAGE_PATH", "./local_storage")

# SQLite path (fallback)
SQLITE_DB_PATH = "medical_web_data.db"

print(f"🔧 Configuration loaded:")
print(f"   Environment: {ENVIRONMENT}")
print(f"   Database: {'Supabase' if USE_SUPABASE else 'SQLite'}")
print(f"   Local Storage: {LOCAL_STORAGE_PATH}")
