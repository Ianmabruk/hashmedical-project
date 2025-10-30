#!/usr/bin/env python3
import sqlite3
import os

def migrate_database():
    db_path = 'instance/hashmedical.db'
    
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if profile_image column exists
        cursor.execute("PRAGMA table_info(admin)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'profile_image' not in columns:
            print("🔧 Adding profile_image column to admin table...")
            cursor.execute("ALTER TABLE admin ADD COLUMN profile_image TEXT")
            conn.commit()
            print("✅ Migration completed successfully!")
        else:
            print("✅ Database is already up to date!")
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    migrate_database()