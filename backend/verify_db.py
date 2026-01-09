#!/usr/bin/env python3
"""
Script to verify the database schema and show table information.
"""

import sqlite3
import sys
from pathlib import Path

def verify_database():
    db_path = Path("lms.db")
    
    if not db_path.exists():
        print("Database file not found!")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print("Database Tables:")
        print("=" * 50)
        
        for table in tables:
            table_name = table[0]
            print(f"\n{table_name}:")
            
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            for col in columns:
                col_id, name, col_type, not_null, default, pk = col
                pk_str = " (PRIMARY KEY)" if pk else ""
                not_null_str = " NOT NULL" if not_null else ""
                default_str = f" DEFAULT {default}" if default else ""
                print(f"  - {name}: {col_type}{not_null_str}{default_str}{pk_str}")
        
        conn.close()
        print(f"\nDatabase verification completed successfully!")
        print(f"Total tables: {len(tables)}")
        return True
        
    except Exception as e:
        print(f"Error verifying database: {e}")
        return False

if __name__ == "__main__":
    success = verify_database()
    sys.exit(0 if success else 1)