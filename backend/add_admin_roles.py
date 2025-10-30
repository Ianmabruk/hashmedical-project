#!/usr/bin/env python3
import sqlite3
import os
import json

def add_admin_roles():
    db_path = 'instance/hashmedical.db'
    
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if role and permissions columns exist
        cursor.execute("PRAGMA table_info(admin)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'role' not in columns:
            print("🔧 Adding role column to admin table...")
            cursor.execute("ALTER TABLE admin ADD COLUMN role TEXT DEFAULT 'worker'")
        
        if 'permissions' not in columns:
            print("🔧 Adding permissions column to admin table...")
            cursor.execute("ALTER TABLE admin ADD COLUMN permissions TEXT")
        
        # Set default permissions for existing admins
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
        
        # Update existing admin (first one) to be super admin
        cursor.execute("SELECT id FROM admin ORDER BY id LIMIT 1")
        first_admin = cursor.fetchone()
        
        if first_admin:
            cursor.execute(
                "UPDATE admin SET role = 'admin', permissions = ? WHERE id = ?",
                (json.dumps(default_permissions), first_admin[0])
            )
            print(f"✅ Updated admin ID {first_admin[0]} to super admin with full permissions")
        
        # Update other admins with default worker permissions
        worker_permissions = {
            'view_products': True,
            'manage_products': False,
            'view_orders': True,
            'manage_orders': False,
            'view_messages': True,
            'view_analytics': False,
            'manage_ads': False,
            'view_delivery': True
        }
        
        cursor.execute(
            "UPDATE admin SET permissions = ? WHERE role IS NULL OR role = 'worker'",
            (json.dumps(worker_permissions),)
        )
        
        conn.commit()
        print("✅ Admin roles and permissions migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_admin_roles()