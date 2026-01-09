#!/usr/bin/env python3
"""
Database migration script for the Learning Management System.
This script initializes the database and optionally seeds it with sample data.
"""

import argparse
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from app.db.init_db import init_db
from app.db.seed_data import create_seed_data


def main():
    parser = argparse.ArgumentParser(description="Database migration script")
    parser.add_argument(
        "--seed", 
        action="store_true", 
        help="Create seed data after initializing database"
    )
    parser.add_argument(
        "--force-seed",
        action="store_true",
        help="Force create seed data even if it already exists"
    )
    
    args = parser.parse_args()
    
    try:
        print("Initializing database...")
        init_db()
        print("Database initialized successfully!")
        
        if args.seed or args.force_seed:
            print("Creating seed data...")
            create_seed_data()
            print("Seed data created successfully!")
            
    except Exception as e:
        print(f"Error during migration: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()