"""
═══════════════════════════════════════════════════════════════
SQLITE TO SUPABASE MIGRATION SCRIPT
Migrate existing SQLite data to Supabase PostgreSQL
═══════════════════════════════════════════════════════════════
"""

import sqlite3
import pandas as pd
from datetime import datetime
from typing import Dict, List
import json
from src.supabase_database import get_supabase_db

class DataMigrator:
    """Migrate data from SQLite to Supabase"""
    
    def __init__(self, sqlite_path: str = "medical_web_data.db"):
        self.sqlite_path = sqlite_path
        self.sqlite_conn = None
        self.supabase_db = None
        self.patient_id_mapping = {}  # Old ID -> New ID
        self.test_id_mapping = {}
        self.study_id_mapping = {}
        self.group_id_mapping = {}
        
    def connect(self):
        """Connect to both databases"""
        print("🔌 Connecting to databases...")
        self.sqlite_conn = sqlite3.connect(self.sqlite_path)
        self.supabase_db = get_supabase_db()
        print("✅ Connected to SQLite and Supabase")
    
    def migrate_patients(self):
        """Migrate patients table"""
        print("\n" + "="*60)
        print("👥 MIGRATING PATIENTS")
        print("="*60)
        
        try:
            patients = pd.read_sql("SELECT * FROM patients", self.sqlite_conn)
            print(f"📊 Found {len(patients)} patients to migrate")
            
            success_count = 0
            error_count = 0
            
            for _, patient in patients.iterrows():
                try:
                    old_id = patient['patient_id']
                    
                    # Create patient in Supabase
                    new_id = self.supabase_db.create_patient(
                        name=str(patient['name']) if pd.notna(patient['name']) else "Unknown",
                        age=int(patient['age']) if pd.notna(patient['age']) else None,
                        gender=str(patient['gender']) if pd.notna(patient['gender']) else "Unknown",
                        contact=str(patient['contact']) if pd.notna(patient.get('contact')) else None
                    )
                    
                    # Map old ID to new ID
                    self.patient_id_mapping[old_id] = new_id
                    success_count += 1
                    print(f"  ✅ {patient['name']} (ID: {old_id} → {new_id})")
                    
                except Exception as e:
                    error_count += 1
                    print(f"  ❌ Error migrating patient {patient['name']}: {e}")
            
            print(f"\n📈 Results: {success_count} succeeded, {error_count} failed")
            return success_count
            
        except Exception as e:
            print(f"❌ Fatal error migrating patients: {e}")
            return 0
    
    def migrate_blood_tests(self):
        """Migrate blood tests table"""
        print("\n" + "="*60)
        print("🩸 MIGRATING BLOOD TESTS")
        print("="*60)
        
        try:
            tests = pd.read_sql("SELECT * FROM blood_tests", self.sqlite_conn)
            print(f"📊 Found {len(tests)} blood tests to migrate")
            
            success_count = 0
            error_count = 0
            
            for _, test in tests.iterrows():
                try:
                    old_test_id = test['test_id']
                    old_patient_id = test['patient_id']
                    
                    # Get new patient ID
                    if old_patient_id not in self.patient_id_mapping:
                        print(f"  ⚠️  Skipping test {old_test_id}: Patient {old_patient_id} not found")
                        error_count += 1
                        continue
                    
                    new_patient_id = self.patient_id_mapping[old_patient_id]
                    
                    # Prepare test data
                    test_data = {
                        'hemoglobin': float(test['hemoglobin']) if pd.notna(test.get('hemoglobin')) else None,
                        'wbc_count': float(test['wbc_count']) if pd.notna(test.get('wbc_count')) else None,
                        'rbc_count': float(test['rbc_count']) if pd.notna(test.get('rbc_count')) else None,
                        'platelet_count': float(test['platelet_count']) if pd.notna(test.get('platelet_count')) else None,
                        'glucose': float(test['glucose']) if pd.notna(test.get('glucose')) else None,
                        'cholesterol': float(test['cholesterol']) if pd.notna(test.get('cholesterol')) else None,
                        'triglycerides': float(test['triglycerides']) if pd.notna(test.get('triglycerides')) else None,
                        'creatinine': float(test['creatinine']) if pd.notna(test.get('creatinine')) else None,
                        'alt_sgpt': float(test['alt_sgpt']) if pd.notna(test.get('alt_sgpt')) else None,
                        'ast_sgot': float(test['ast_sgot']) if pd.notna(test.get('ast_sgot')) else None,
                        'uploaded_file': str(test['uploaded_file']) if pd.notna(test.get('uploaded_file')) else None,
                        'raw_data': str(test['raw_data']) if pd.notna(test.get('raw_data')) else None
                    }
                    
                    # Create blood test in Supabase
                    new_test_id = self.supabase_db.create_blood_test(
                        patient_id=new_patient_id,
                        test_date=test['test_date'],
                        test_data=test_data
                    )
                    
                    # Map old ID to new ID
                    self.test_id_mapping[old_test_id] = new_test_id
                    success_count += 1
                    print(f"  ✅ Test {old_test_id} → {new_test_id} (Patient: {new_patient_id})")
                    
                except Exception as e:
                    error_count += 1
                    print(f"  ❌ Error migrating test {old_test_id}: {e}")
            
            print(f"\n📈 Results: {success_count} succeeded, {error_count} failed")
            return success_count
            
        except Exception as e:
            print(f"❌ Fatal error migrating blood tests: {e}")
            return 0
    
    def migrate_test_parameters(self):
        """Migrate test parameters table"""
        print("\n" + "="*60)
        print("📊 MIGRATING TEST PARAMETERS")
        print("="*60)
        
        try:
            params = pd.read_sql("SELECT * FROM test_parameters", self.sqlite_conn)
            print(f"📊 Found {len(params)} test parameters to migrate")
            
            # Group by test_id for batch insert
            grouped = params.groupby('test_id')
            success_count = 0
            error_count = 0
            
            for old_test_id, group in grouped:
                try:
                    # Get new test ID
                    if old_test_id not in self.test_id_mapping:
                        print(f"  ⚠️  Skipping parameters for test {old_test_id}: Test not found")
                        error_count += len(group)
                        continue
                    
                    new_test_id = self.test_id_mapping[old_test_id]
                    
                    # Prepare parameters list
                    param_list = []
                    for _, param in group.iterrows():
                        param_dict = {
                            'parameter_name': str(param['parameter_name']) if pd.notna(param.get('parameter_name')) else None,
                            'normalized_name': str(param['normalized_name']) if pd.notna(param.get('normalized_name')) else None,
                            'value': float(param['value']) if pd.notna(param.get('value')) else None,
                            'value_text': str(param['value_text']) if pd.notna(param.get('value_text')) else None,
                            'unit': str(param['unit']) if pd.notna(param.get('unit')) else None,
                            'ref_min': float(param['ref_min']) if pd.notna(param.get('ref_min')) else None,
                            'ref_max': float(param['ref_max']) if pd.notna(param.get('ref_max')) else None,
                            'category': str(param['category']) if pd.notna(param.get('category')) else None,
                            'raw_name': str(param['raw_name']) if pd.notna(param.get('raw_name')) else None
                        }
                        param_list.append(param_dict)
                    
                    # Batch insert
                    self.supabase_db.save_test_parameters(new_test_id, param_list)
                    success_count += len(param_list)
                    print(f"  ✅ Test {new_test_id}: {len(param_list)} parameters")
                    
                except Exception as e:
                    error_count += len(group)
                    print(f"  ❌ Error migrating parameters for test {old_test_id}: {e}")
            
            print(f"\n📈 Results: {success_count} succeeded, {error_count} failed")
            return success_count
            
        except Exception as e:
            print(f"❌ Fatal error migrating test parameters: {e}")
            return 0
    
    def migrate_documents(self):
        """Migrate documents table (markdown only)"""
        print("\n" + "="*60)
        print("📄 MIGRATING DOCUMENTS (Markdown only)")
        print("="*60)
        
        try:
            docs = pd.read_sql("SELECT * FROM documents", self.sqlite_conn)
            print(f"📊 Found {len(docs)} documents to migrate")
            
            success_count = 0
            error_count = 0
            
            for _, doc in docs.iterrows():
                try:
                    old_patient_id = doc['patient_id']
                    
                    # Get new patient ID
                    if old_patient_id not in self.patient_id_mapping:
                        print(f"  ⚠️  Skipping document: Patient {old_patient_id} not found")
                        error_count += 1
                        continue
                    
                    new_patient_id = self.patient_id_mapping[old_patient_id]
                    
                    # Extract markdown content (if available)
                    markdown_content = str(doc.get('processed_text', '')) if pd.notna(doc.get('processed_text')) else ""
                    
                    # Save document markdown
                    doc_id = self.supabase_db.save_document_markdown(
                        patient_id=new_patient_id,
                        file_name=str(doc['file_name']) if pd.notna(doc.get('file_name')) else "unknown.pdf",
                        markdown_content=markdown_content,
                        file_type=str(doc['file_type']) if pd.notna(doc.get('file_type')) else "pdf"
                    )
                    
                    success_count += 1
                    print(f"  ✅ Document {doc_id}: {doc.get('file_name', 'unknown')}")
                    
                except Exception as e:
                    error_count += 1
                    print(f"  ❌ Error migrating document: {e}")
            
            print(f"\n📈 Results: {success_count} succeeded, {error_count} failed")
            return success_count
            
        except Exception as e:
            print(f"❌ Fatal error migrating documents: {e}")
            return 0
    
    def migrate_studies(self):
        """Migrate studies table"""
        print("\n" + "="*60)
        print("🔬 MIGRATING STUDIES")
        print("="*60)
        
        try:
            studies = pd.read_sql("SELECT * FROM studies", self.sqlite_conn)
            print(f"📊 Found {len(studies)} studies to migrate")
            
            success_count = 0
            error_count = 0
            
            for _, study in studies.iterrows():
                try:
                    old_study_id = study['study_id']
                    
                    study_data = {
                        'study_name': str(study['study_name']),
                        'description': str(study['description']) if pd.notna(study.get('description')) else None,
                        'disease_type': str(study['disease_type']) if pd.notna(study.get('disease_type')) else None,
                        'tags': str(study['tags']) if pd.notna(study.get('tags')) else None,
                        'hospital': str(study['hospital']) if pd.notna(study.get('hospital')) else None,
                        'doctor_name': str(study['doctor_name']) if pd.notna(study.get('doctor_name')) else None,
                        'start_date': str(study['start_date']) if pd.notna(study.get('start_date')) else None,
                        'end_date': str(study['end_date']) if pd.notna(study.get('end_date')) else None,
                        'status': str(study['status']) if pd.notna(study.get('status')) else 'active'
                    }
                    
                    new_study_id = self.supabase_db.create_study(study_data)
                    self.study_id_mapping[old_study_id] = new_study_id
                    success_count += 1
                    print(f"  ✅ {study['study_name']} (ID: {old_study_id} → {new_study_id})")
                    
                except Exception as e:
                    error_count += 1
                    print(f"  ❌ Error migrating study {study.get('study_name')}: {e}")
            
            print(f"\n📈 Results: {success_count} succeeded, {error_count} failed")
            return success_count
            
        except Exception as e:
            print(f"❌ Fatal error migrating studies: {e}")
            return 0
    
    def migrate_study_groups(self):
        """Migrate study groups table"""
        print("\n" + "="*60)
        print("👥 MIGRATING STUDY GROUPS")
        print("="*60)
        
        try:
            groups = pd.read_sql("SELECT * FROM study_groups", self.sqlite_conn)
            print(f"📊 Found {len(groups)} study groups to migrate")
            
            success_count = 0
            error_count = 0
            
            for _, group in groups.iterrows():
                try:
                    old_group_id = group['group_id']
                    old_study_id = group['study_id']
                    
                    if old_study_id not in self.study_id_mapping:
                        print(f"  ⚠️  Skipping group: Study {old_study_id} not found")
                        error_count += 1
                        continue
                    
                    new_study_id = self.study_id_mapping[old_study_id]
                    
                    new_group_id = self.supabase_db.create_study_group(
                        study_id=new_study_id,
                        group_name=str(group['group_name']),
                        description=str(group['description']) if pd.notna(group.get('description')) else "",
                        color=str(group['color']) if pd.notna(group.get('color')) else "#3B82F6"
                    )
                    
                    self.group_id_mapping[old_group_id] = new_group_id
                    success_count += 1
                    print(f"  ✅ {group['group_name']} (ID: {old_group_id} → {new_group_id})")
                    
                except Exception as e:
                    error_count += 1
                    print(f"  ❌ Error migrating group: {e}")
            
            print(f"\n📈 Results: {success_count} succeeded, {error_count} failed")
            return success_count
            
        except Exception as e:
            print(f"❌ Fatal error migrating study groups: {e}")
            return 0
    
    def migrate_study_patients(self):
        """Migrate study patients table"""
        print("\n" + "="*60)
        print("🔗 MIGRATING STUDY PATIENTS")
        print("="*60)
        
        try:
            study_patients = pd.read_sql("SELECT * FROM study_patients", self.sqlite_conn)
            print(f"📊 Found {len(study_patients)} study-patient relationships to migrate")
            
            success_count = 0
            error_count = 0
            
            for _, sp in study_patients.iterrows():
                try:
                    old_study_id = sp['study_id']
                    old_patient_id = sp['patient_id']
                    old_group_id = sp['group_id'] if pd.notna(sp.get('group_id')) else None
                    
                    # Map IDs
                    if old_study_id not in self.study_id_mapping:
                        error_count += 1
                        continue
                    if old_patient_id not in self.patient_id_mapping:
                        error_count += 1
                        continue
                    
                    new_study_id = self.study_id_mapping[old_study_id]
                    new_patient_id = self.patient_id_mapping[old_patient_id]
                    new_group_id = self.group_id_mapping.get(old_group_id) if old_group_id else None
                    
                    self.supabase_db.add_patient_to_study(
                        study_id=new_study_id,
                        patient_id=new_patient_id,
                        group_id=new_group_id
                    )
                    
                    success_count += 1
                    print(f"  ✅ Study {new_study_id} + Patient {new_patient_id}")
                    
                except Exception as e:
                    error_count += 1
                    print(f"  ❌ Error: {e}")
            
            print(f"\n📈 Results: {success_count} succeeded, {error_count} failed")
            return success_count
            
        except Exception as e:
            print(f"❌ Fatal error migrating study patients: {e}")
            return 0
    
    def run_full_migration(self):
        """Run complete migration"""
        print("\n" + "="*60)
        print("🚀 STARTING FULL MIGRATION")
        print("="*60)
        print(f"Source: SQLite ({self.sqlite_path})")
        print(f"Destination: Supabase")
        print("="*60)
        
        self.connect()
        
        # Migration order matters (due to foreign keys)
        results = {
            'patients': self.migrate_patients(),
            'blood_tests': self.migrate_blood_tests(),
            'test_parameters': self.migrate_test_parameters(),
            'documents': self.migrate_documents(),
            'studies': self.migrate_studies(),
            'study_groups': self.migrate_study_groups(),
            'study_patients': self.migrate_study_patients()
        }
        
        # Summary
        print("\n" + "="*60)
        print("📊 MIGRATION SUMMARY")
        print("="*60)
        for table, count in results.items():
            print(f"  {table:20s}: {count:5d} records")
        print("="*60)
        print(f"✅ Total migrated: {sum(results.values())} records")
        print("="*60)
        
        self.sqlite_conn.close()
        print("\n🎉 Migration complete!")


if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║         SQLITE TO SUPABASE MIGRATION TOOL                     ║
    ║                                                               ║
    ║  This will migrate all data from SQLite to Supabase          ║
    ║  Make sure you have:                                         ║
    ║    1. Created Supabase project                               ║
    ║    2. Run supabase_schema.sql                                ║
    ║    3. Configured .env with credentials                       ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    response = input("Do you want to proceed? (yes/no): ")
    if response.lower() != 'yes':
        print("❌ Migration cancelled")
        exit()
    
    # Run migration
    migrator = DataMigrator("medical_web_data.db")
    migrator.run_full_migration()
