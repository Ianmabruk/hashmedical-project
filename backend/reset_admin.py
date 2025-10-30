#!/usr/bin/env python3
import sqlite3
import json
from werkzeug.security import generate_password_hash

# Connect to database
conn = sqlite3.connect('hashmedical.db')
cursor = conn.cursor()

# New admin credentials
email = "admin@hashmedical.com"
password = "admin123"
name = "Admin"
phone = "+254700123456"

# Full permissions
permissions = {
    'view_products': True,
    'manage_products': True,
    'view_orders': True,
    'manage_orders': True,
    'view_messages': True,
    'view_analytics': True,
    'manage_ads': True,
    'view_delivery': True
}

# Hash the password
password_hash = generate_password_hash(password)

try:
    # Delete existing admin
    cursor.execute("DELETE FROM admin WHERE email = ?", (email,))
    
    # Insert new admin
    cursor.execute("""
        INSERT INTO admin (name, email, phone, password_hash, role, permissions)
        VALUES (?, ?, ?, ?, 'admin', ?)
    """, (name, email, phone, password_hash, json.dumps(permissions)))
    
    conn.commit()
    print("✅ Admin credentials reset successfully!")
    print(f"📧 Email: {email}")
    print(f"🔑 Password: {password}")
    print("🔐 Role: admin (full permissions)")
    
except Exception as e:
    print(f"❌ Error: {e}")
    
finally:
    conn.close()