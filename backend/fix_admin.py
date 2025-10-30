#!/usr/bin/env python3
import sqlite3
import json

# Connect to database
conn = sqlite3.connect('hashmedical.db')
cursor = conn.cursor()

# Update admin permissions and role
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

cursor.execute("""
    UPDATE admin 
    SET role = 'admin', permissions = ? 
    WHERE email = 'admin@hashmedical.com'
""", (json.dumps(permissions),))

conn.commit()
conn.close()

print("✅ Admin permissions updated successfully!")
print("Admin now has full access with role 'admin'")