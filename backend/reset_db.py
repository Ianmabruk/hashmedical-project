#!/usr/bin/env python3
"""
Database reset script for HashMedical
This will recreate the database with the latest schema
"""

import os
import sys
from app import app, db

def reset_database():
    """Reset the database with fresh schema"""
    with app.app_context():
        try:
            # Remove existing database file
            db_path = 'hashmedical.db'
            if os.path.exists(db_path):
                os.remove(db_path)
                print(f"✅ Removed existing database: {db_path}")
            
            # Create fresh database with all tables
            db.create_all()
            print("✅ Created fresh database with latest schema")
            
            # Import models to ensure they're registered
            from app import Admin, Product, Order, Contact, User, AdminSettings
            
            # Create default admin
            from werkzeug.security import generate_password_hash
            import json
            
            default_permissions = {
                'view_products': True,
                'manage_products': True,
                'view_orders': True,
                'manage_orders': True,
                'view_messages': True,
                'view_analytics': True,
                'manage_ads': True,
                'view_delivery': True
            }
            
            default_admin = Admin(
                name='Admin',
                email='admin@hashmedical.com',
                phone='+1234567890',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                permissions=json.dumps(default_permissions)
            )
            db.session.add(default_admin)
            
            # Create admin settings
            settings = AdminSettings(max_admins=5, require_approval=True)
            db.session.add(settings)
            
            db.session.commit()
            print("✅ Created default admin: admin@hashmedical.com / admin123")
            print("✅ Database reset completed successfully!")
            
        except Exception as e:
            print(f"❌ Database reset failed: {e}")
            return False
    
    return True

if __name__ == '__main__':
    print("🔄 Resetting HashMedical database...")
    if reset_database():
        print("🎉 Database reset successful! You can now start the server.")
    else:
        print("💥 Database reset failed!")
        sys.exit(1)