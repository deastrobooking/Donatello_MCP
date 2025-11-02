"""
Database initialization script
Creates all tables and optionally seeds initial data

Run from project root: python -m backend.database.init_db
"""
import sys
import os

# Add project root to path when run as script
if __name__ == "__main__":
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, project_root)

from backend.database.connection import Base, engine, SessionLocal
from backend.models import User, Dataset, Job, Annotation, Comment
from backend.auth.security import hash_password
from backend.models.user import UserRole


def init_database():
    """Initialize database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully")


def seed_initial_data():
    """Seed database with initial admin user"""
    db = SessionLocal()
    try:
        # Check if admin user already exists
        admin = db.query(User).filter(User.email == "admin@donatello.local").first()
        if admin:
            print("Admin user already exists")
            return
        
        # Create admin user
        admin = User(
            email="admin@donatello.local",
            username="admin",
            full_name="Administrator",
            hashed_password=hash_password("admin123"),
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True
        )
        db.add(admin)
        db.commit()
        print("✅ Created admin user (email: admin@donatello.local, password: admin123)")
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
    seed_initial_data()
