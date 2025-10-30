#!/usr/bin/env python3
import sqlite3
import os

def add_admin_settings_table():
    db_path = 'instance/hashmedical.db'
    
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Create admin_settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                max_admins INTEGER DEFAULT 5,
                require_approval BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert default settings if none exist
        cursor.execute("SELECT COUNT(*) FROM admin_settings")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO admin_settings (max_admins, require_approval) VALUES (5, 1)"
            )
        
        conn.commit()
        print("✅ Admin settings table created successfully!")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_admin_settings_table()