#!/usr/bin/env python3
"""
Database schema creation script
"""

import os
import sys
from flask import Flask

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from models.inventory import db, Item, InventoryRecord, InventorySummary, SystemConfig

# Create app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def create_schema():
    """Create database schema"""
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("Database schema created successfully!")

if __name__ == '__main__':
    create_schema()