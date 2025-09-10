#!/usr/bin/env python3
"""Initialize database and create admin user"""

from sqlalchemy.orm import Session
from database import SessionLocal, init_db
from models import User
from auth import get_password_hash

def create_admin_user():
    """Create default admin user"""
    db = SessionLocal()
    try:
        # Check if admin exists
        admin = db.query(User).filter(User.role == "admin").first()
        if not admin:
            admin_user = User(
                email="admin@awmp.com",
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                role="admin"
            )
            db.add(admin_user)
            db.commit()
            print("Admin user created: admin@awmp.com / admin123")
        else:
            print("Admin user already exists")
    finally:
        db.close()

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    create_admin_user()
    print("Database initialization complete!")
