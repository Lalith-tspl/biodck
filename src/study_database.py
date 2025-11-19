"""
═══════════════════════════════════════════════════════════════
STUDY MANAGEMENT DATABASE EXTENSION
Extends medical_document_processor with study/group management
═══════════════════════════════════════════════════════════════
"""

import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import pandas as pd
import math


class StudyDatabaseManager:
    """Manage studies, groups, and analytics in SQLite database"""
    
    def __init__(self, db_path: str = "medical_data.db"):
        """Initialize with same database as MedicalProcessingPipeline"""
        self.db_path = db_path
        self.conn = None
        self.create_study_tables()
    
    def get_connection(self):
        """Get thread-safe database connection"""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        return self.conn
    
    def create_study_tables(self):
        """Create study management tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Studies table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS studies (
                study_id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_name TEXT NOT NULL,
                description TEXT,
                disease_type TEXT,
                tags TEXT,
                hospital TEXT,
                doctor_name TEXT,
                start_date DATE,
                end_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active'
            )
        """)
        
        # Study groups table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_groups (
                group_id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                group_name TEXT NOT NULL,
                description TEXT,
                color TEXT DEFAULT '#3B82F6',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (study_id) REFERENCES studies(study_id) ON DELETE CASCADE
            )
        """)
        
        # Study patients (many-to-many)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                patient_id INTEGER NOT NULL,
                group_id INTEGER,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (study_id) REFERENCES studies(study_id) ON DELETE CASCADE,
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE,
                FOREIGN KEY (group_id) REFERENCES study_groups(group_id) ON DELETE SET NULL,
                UNIQUE(study_id, patient_id)
            )
        """)
        
        # Study parameters (selected for analysis)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_parameters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                parameter_name TEXT NOT NULL,
                normalized_name TEXT NOT NULL,
                parameter_type TEXT,
                is_selected BOOLEAN DEFAULT 1,
                display_order INTEGER DEFAULT 0,
                FOREIGN KEY (study_id) REFERENCES studies(study_id) ON DELETE CASCADE
            )
        """)
        
        # Study analytics (cache results)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_analytics (
                analytics_id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                analytics_type TEXT NOT NULL,
                parameters TEXT,
                results TEXT,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (study_id) REFERENCES studies(study_id) ON DELETE CASCADE
            )
        """)
        
        # Study files (track uploads)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_files (
                file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                patient_id INTEGER,
                file_name TEXT NOT NULL,
                file_type TEXT,
                file_path TEXT,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed BOOLEAN DEFAULT 0,
                FOREIGN KEY (study_id) REFERENCES studies(study_id) ON DELETE CASCADE,
                FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE SET NULL
            )
        """)
        
        # Study findings (AI-generated insights)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_findings (
                finding_id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                finding_type TEXT,
                title TEXT,
                content TEXT,
                confidence REAL,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (study_id) REFERENCES studies(study_id) ON DELETE CASCADE
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_study_patients_study ON study_patients(study_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_study_patients_patient ON study_patients(patient_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_study_groups_study ON study_groups(study_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_study_parameters_study ON study_parameters(study_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_study_analytics_study ON study_analytics(study_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_study_files_study ON study_files(study_id)")
        
        conn.commit()
        print("✅ Study management tables created successfully!")
    
    # ═══════════════════════════════════════════════════════════════
    # STUDY CRUD OPERATIONS
    # ═══════════════════════════════════════════════════════════════
    
    def create_study(self, study_name: str, description: str = None, 
                    disease_type: str = None, tags: List[str] = None,
                    hospital: str = None, doctor_name: str = None,
                    start_date: str = None, end_date: str = None) -> int:
        """Create a new study"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        tags_json = json.dumps(tags) if tags else None
        
        cursor.execute("""
            INSERT INTO studies (
                study_name, description, disease_type, tags, hospital, 
                doctor_name, start_date, end_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (study_name, description, disease_type, tags_json, hospital, 
              doctor_name, start_date, end_date))
        
        conn.commit()
        study_id = cursor.lastrowid
        print(f"✅ Study created: {study_name} (ID: {study_id})")
        return study_id
    
    def get_all_studies(self) -> pd.DataFrame:
        """Get all studies"""
        conn = self.get_connection()
        return pd.read_sql_query("""
            SELECT 
                s.*,
                COUNT(DISTINCT sp.patient_id) as patient_count,
                COUNT(DISTINCT sg.group_id) as group_count
            FROM studies s
            LEFT JOIN study_patients sp ON s.study_id = sp.study_id
            LEFT JOIN study_groups sg ON s.study_id = sg.study_id
            GROUP BY s.study_id
            ORDER BY s.created_at DESC
        """, conn)
    
    def get_study(self, study_id: int) -> Dict:
        """Get study details"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM studies WHERE study_id = ?", (study_id,))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        columns = [desc[0] for desc in cursor.description]
        study = dict(zip(columns, row))
        
        # Parse tags JSON
        if study.get('tags'):
            study['tags'] = json.loads(study['tags'])
        
        # Get patient count
        cursor.execute("""
            SELECT COUNT(DISTINCT patient_id) FROM study_patients 
            WHERE study_id = ?
        """, (study_id,))
        study['patient_count'] = cursor.fetchone()[0]
        
        # Get group count
        cursor.execute("""
            SELECT COUNT(*) FROM study_groups WHERE study_id = ?
        """, (study_id,))
        study['group_count'] = cursor.fetchone()[0]
        
        return study
    
    def update_study(self, study_id: int, **kwargs) -> bool:
        """Update study fields"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Build dynamic UPDATE query
        fields = []
        values = []
        for key, value in kwargs.items():
            if key == 'tags' and isinstance(value, list):
                value = json.dumps(value)
            fields.append(f"{key} = ?")
            values.append(value)
        
        if not fields:
            return False
        
        fields.append("updated_at = CURRENT_TIMESTAMP")
        values.append(study_id)
        
        query = f"UPDATE studies SET {', '.join(fields)} WHERE study_id = ?"
        cursor.execute(query, values)
        conn.commit()
        
        return cursor.rowcount > 0
    
    def delete_study(self, study_id: int) -> bool:
        """Delete study (cascade deletes groups, patients, etc.)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM studies WHERE study_id = ?", (study_id,))
        conn.commit()
        return cursor.rowcount > 0
    
    # ═══════════════════════════════════════════════════════════════
    # GROUP MANAGEMENT
    # ═══════════════════════════════════════════════════════════════
    
    def create_group(self, study_id: int, group_name: str, 
                    description: str = None, color: str = None) -> int:
        """Create a group within a study"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO study_groups (study_id, group_name, description, color)
            VALUES (?, ?, ?, ?)
        """, (study_id, group_name, description, color or '#3B82F6'))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_study_groups(self, study_id: int) -> List[Dict]:
        """Get all groups for a study"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                sg.*,
                COUNT(sp.patient_id) as patient_count
            FROM study_groups sg
            LEFT JOIN study_patients sp ON sg.group_id = sp.group_id
            WHERE sg.study_id = ?
            GROUP BY sg.group_id
            ORDER BY sg.created_at
        """, (study_id,))
        
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def add_patients_to_group(self, group_id: int, patient_ids: List[int]) -> int:
        """Add patients to a group"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get study_id from group
        cursor.execute("SELECT study_id FROM study_groups WHERE group_id = ?", (group_id,))
        result = cursor.fetchone()
        if not result:
            return 0
        
        study_id = result[0]
        count = 0
        
        for patient_id in patient_ids:
            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO study_patients (study_id, patient_id, group_id)
                    VALUES (?, ?, ?)
                """, (study_id, patient_id, group_id))
                count += 1
            except sqlite3.IntegrityError:
                continue
        
        conn.commit()
        return count
    
    def remove_patient_from_group(self, patient_id: int, group_id: int) -> bool:
        """Remove patient from group (but keep in study)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE study_patients SET group_id = NULL 
            WHERE patient_id = ? AND group_id = ?
        """, (patient_id, group_id))
        conn.commit()
        return cursor.rowcount > 0
    
    # ═══════════════════════════════════════════════════════════════
    # PATIENT MANAGEMENT
    # ═══════════════════════════════════════════════════════════════
    
    def add_patient_to_study(self, study_id: int, patient_id: int, 
                            group_id: int = None) -> bool:
        """Add patient to study"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO study_patients (study_id, patient_id, group_id)
                VALUES (?, ?, ?)
            """, (study_id, patient_id, group_id))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_study_patients(self, study_id: int, group_id: int = None) -> pd.DataFrame:
        """Get patients in a study, optionally filtered by group"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Check if patients table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='patients'")
            if not cursor.fetchone():
                print("[ERROR] 'patients' table does not exist!")
                return pd.DataFrame()
            
            # Check if study_patients table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='study_patients'")
            if not cursor.fetchone():
                print("[ERROR] 'study_patients' table does not exist!")
                return pd.DataFrame()
            
            # First, check what's in study_patients for this study
            cursor.execute("SELECT COUNT(*) FROM study_patients WHERE study_id = ?", (study_id,))
            sp_count = cursor.fetchone()[0]
            print(f"[DEBUG] Found {sp_count} entries in study_patients for study_id={study_id}")
            
            if group_id:
                query = """
                    SELECT p.*, sp.group_id, sp.added_at
                    FROM patients p
                    INNER JOIN study_patients sp ON p.patient_id = sp.patient_id
                    WHERE sp.study_id = ? AND sp.group_id = ?
                    ORDER BY sp.added_at DESC
                """
                df = pd.read_sql_query(query, conn, params=(study_id, group_id))
            else:
                query = """
                    SELECT p.*, sp.group_id, sp.added_at
                    FROM patients p
                    INNER JOIN study_patients sp ON p.patient_id = sp.patient_id
                    WHERE sp.study_id = ?
                    ORDER BY sp.added_at DESC
                """
                df = pd.read_sql_query(query, conn, params=(study_id,))
            
            # Debug logging
            print(f"[DEBUG] get_study_patients called for study_id={study_id}, group_id={group_id}")
            print(f"[DEBUG] Query returned {len(df)} patients")
            if len(df) > 0:
                print(f"[DEBUG] Sample patient columns: {list(df.columns)}")
                print(f"[DEBUG] Sample patient: {df.iloc[0].to_dict()}")
            
            return df
            
        except Exception as e:
            print(f"[ERROR] get_study_patients failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def remove_patient_from_study(self, study_id: int, patient_id: int) -> bool:
        """Remove patient from study entirely"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM study_patients 
            WHERE study_id = ? AND patient_id = ?
        """, (study_id, patient_id))
        conn.commit()
        return cursor.rowcount > 0
    
    # ═══════════════════════════════════════════════════════════════
    # PARAMETER SELECTION
    # ═══════════════════════════════════════════════════════════════
    
    def get_available_parameters(self, study_id: int) -> List[Dict]:
        """Get all unique parameters from study patients"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT DISTINCT 
                tp.parameter_name,
                tp.normalized_name,
                tp.unit,
                tp.category,
                COUNT(DISTINCT tp.test_id) as test_count
            FROM test_parameters tp
            JOIN blood_tests bt ON tp.test_id = bt.test_id
            JOIN study_patients sp ON bt.patient_id = sp.patient_id
            WHERE sp.study_id = ?
            GROUP BY tp.normalized_name
            ORDER BY tp.category, tp.parameter_name
        """, (study_id,))
        
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def select_parameters(self, study_id: int, parameters: List[Dict]) -> int:
        """Select parameters for analysis"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Clear existing selections
        cursor.execute("DELETE FROM study_parameters WHERE study_id = ?", (study_id,))
        
        # Insert new selections
        count = 0
        for idx, param in enumerate(parameters):
            cursor.execute("""
                INSERT INTO study_parameters (
                    study_id, parameter_name, normalized_name, 
                    parameter_type, display_order
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                study_id, 
                param.get('parameter_name', param.get('name')),
                param.get('normalized_name', param.get('name')),
                param.get('parameter_type', 'lab_value'),
                idx
            ))
            count += 1
        
        conn.commit()
        return count
    
    def get_selected_parameters(self, study_id: int) -> List[Dict]:
        """Get selected parameters for a study"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM study_parameters 
            WHERE study_id = ? AND is_selected = 1
            ORDER BY display_order
        """, (study_id,))
        
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # ═══════════════════════════════════════════════════════════════
    # ANALYTICS CACHE
    # ═══════════════════════════════════════════════════════════════
    
    def save_analytics(self, study_id: int, analytics_type: str, 
                      parameters: List[str], results: Dict) -> int:
        """Save analytics results"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Custom JSON encoder to handle NaN/inf values
        def clean_for_json(obj):
            """Recursively clean NaN/inf from nested structures"""
            if isinstance(obj, dict):
                return {k: clean_for_json(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [clean_for_json(item) for item in obj]
            elif isinstance(obj, float):
                if math.isnan(obj) or math.isinf(obj):
                    return None
                return obj
            return obj
        
        cleaned_results = clean_for_json(results)
        
        cursor.execute("""
            INSERT INTO study_analytics (study_id, analytics_type, parameters, results)
            VALUES (?, ?, ?, ?)
        """, (study_id, analytics_type, json.dumps(parameters), json.dumps(cleaned_results)))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_analytics(self, study_id: int, analytics_type: str = None) -> List[Dict]:
        """Get cached analytics results"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if analytics_type:
            cursor.execute("""
                SELECT * FROM study_analytics 
                WHERE study_id = ? AND analytics_type = ?
                ORDER BY generated_at DESC
            """, (study_id, analytics_type))
        else:
            cursor.execute("""
                SELECT * FROM study_analytics 
                WHERE study_id = ?
                ORDER BY generated_at DESC
            """, (study_id,))
        
        columns = [desc[0] for desc in cursor.description]
        results = []
        for row in cursor.fetchall():
            result = dict(zip(columns, row))
            result['parameters'] = json.loads(result['parameters'])
            result['results'] = json.loads(result['results'])
            results.append(result)
        
        return results
    
    # ═══════════════════════════════════════════════════════════════
    # FILE TRACKING
    # ═══════════════════════════════════════════════════════════════
    
    def add_study_file(self, study_id: int, file_name: str, file_type: str,
                      patient_id: int = None, file_path: str = None) -> int:
        """Track uploaded file"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO study_files (study_id, patient_id, file_name, file_type, file_path)
            VALUES (?, ?, ?, ?, ?)
        """, (study_id, patient_id, file_name, file_type, file_path))
        
        conn.commit()
        return cursor.lastrowid
    
    def mark_file_processed(self, file_id: int) -> bool:
        """Mark file as processed"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE study_files SET processed = 1 WHERE file_id = ?
        """, (file_id,))
        conn.commit()
        return cursor.rowcount > 0
    
    def get_study_files(self, study_id: int) -> List[Dict]:
        """Get all files for a study"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT sf.*, p.name as patient_name
            FROM study_files sf
            LEFT JOIN patients p ON sf.patient_id = p.patient_id
            WHERE sf.study_id = ?
            ORDER BY sf.upload_date DESC
        """, (study_id,))
        
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # ═══════════════════════════════════════════════════════════════
    # FINDINGS MANAGEMENT
    # ═══════════════════════════════════════════════════════════════
    
    def save_finding(self, study_id: int, finding_type: str, title: str,
                    content: str, confidence: float = None) -> int:
        """Save AI-generated finding"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO study_findings (study_id, finding_type, title, content, confidence)
            VALUES (?, ?, ?, ?, ?)
        """, (study_id, finding_type, title, content, confidence))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_study_findings(self, study_id: int) -> List[Dict]:
        """Get all findings for a study"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM study_findings 
            WHERE study_id = ?
            ORDER BY generated_at DESC
        """, (study_id,))
        
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


# ═══════════════════════════════════════════════════════════════
# MIGRATION SCRIPT
# ═══════════════════════════════════════════════════════════════

def migrate_database(db_path: str = "medical_web_data.db"):
    """Run migration to add study tables to existing database"""
    print("🔄 Running database migration...")
    study_db = StudyDatabaseManager(db_path)
    print("✅ Migration complete!")
    return study_db


if __name__ == "__main__":
    # Run migration
    migrate_database()
