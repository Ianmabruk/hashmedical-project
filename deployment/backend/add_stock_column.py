#!/usr/bin/env python3
import sqlite3
import os

def add_stock_column():
    db_path = 'instance/hashmedical.db'
    
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if stock column exists
        cursor.execute("PRAGMA table_info(product)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'stock' not in columns:
            print("🔧 Adding stock column to product table...")
            cursor.execute("ALTER TABLE product ADD COLUMN stock INTEGER DEFAULT 0")
            # Set default stock for existing products
            cursor.execute("UPDATE product SET stock = 50 WHERE stock IS NULL OR stock = 0")
            conn.commit()
            print("✅ Stock column added successfully!")
        else:
            print("✅ Stock column already exists!")
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_stock_column()