"""
Database initialization script.
Run this script to create all database tables.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from models import db


def init_database():
    """Initialize the database with all tables"""
    with app.app_context():
        # Drop all tables (optional - comment out if you want to keep data)
        # db.drop_all()
        
        # Create all tables
        db.create_all()
        
        print("✅ All database tables created successfully!")
        print("\nTables created:")
        print("  - users")
        print("  - appointments")
        print("  - conversation_states")


if __name__ == '__main__':
    init_database()

