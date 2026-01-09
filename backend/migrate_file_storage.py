#!/usr/bin/env python3
"""
Migration script to create file storage tables.
Run this script to add file upload functionality to existing database.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.base import Base, engine
from app.models import file_storage
from sqlalchemy import inspect

def main():
    """Create file storage tables if they don't exist."""
    print("🔄 Checking database for file storage tables...")
    
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    required_tables = ['file_attachments', 'file_processing_jobs']
    missing_tables = [table for table in required_tables if table not in existing_tables]
    
    if not missing_tables:
        print("✅ File storage tables already exist!")
        return
    
    print(f"📝 Creating missing tables: {', '.join(missing_tables)}")
    
    try:
        # Create only the file storage tables
        file_storage.FileAttachment.__table__.create(engine, checkfirst=True)
        file_storage.FileProcessingJob.__table__.create(engine, checkfirst=True)
        
        print("✅ File storage tables created successfully!")
        print("📁 Make sure the 'uploads' directory exists in your backend folder")
        print("🚀 You can now use file upload functionality!")
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())