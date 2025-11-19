"""
═══════════════════════════════════════════════════════════════
DATABASE FACTORY
Returns appropriate database instance (SQLite or Supabase)
═══════════════════════════════════════════════════════════════
"""

from src.config import USE_SUPABASE, SQLITE_DB_PATH

_db_instance = None

def get_database():
    """Get database instance (Supabase or SQLite)"""
    global _db_instance
    
    if _db_instance is None:
        if USE_SUPABASE:
            print("📊 Using Supabase database")
            from src.supabase_database import get_supabase_db
            _db_instance = get_supabase_db()
        else:
            print("📊 Using SQLite database")
            from src.medical_document_processor import MedicalDatabase
            _db_instance = MedicalDatabase(SQLITE_DB_PATH)
    
    return _db_instance


def get_study_database():
    """Get study database instance"""
    if USE_SUPABASE:
        # Supabase handles both regular and study data
        return get_database()
    else:
        from src.study_database import StudyDatabaseManager
        return StudyDatabaseManager(SQLITE_DB_PATH)
