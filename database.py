import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_name="finance.db"):
        self.db_name = db_name
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Categories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                type TEXT CHECK(type IN ('income', 'expense')) NOT NULL
            )
        ''')
        
        # Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # Budgets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                month INTEGER NOT NULL,
                year INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (category_id) REFERENCES categories (id),
                UNIQUE(user_id, category_id, month, year)
            )
        ''')
        
        # Insert default categories
        default_categories = [
            ('Salary', 'income'),
            ('Freelance', 'income'),
            ('Investment', 'income'),
            ('Food', 'expense'),
            ('Rent', 'expense'),
            ('Transportation', 'expense'),
            ('Entertainment', 'expense'),
            ('Utilities', 'expense'),
            ('Healthcare', 'expense')
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)
        ''', default_categories)
        
        conn.commit()
        conn.close()
    
    def backup_data(self, backup_file=None):
        if backup_file is None:
            backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        
        try:
            source = sqlite3.connect(self.db_name)
            dest = sqlite3.connect(backup_file)
            
            with dest:
                source.backup(dest)
            
            source.close()
            dest.close()
            return True
        except Exception as e:
            print(f"Backup failed: {e}")
            return False
    
    def restore_data(self, backup_file):
        try:
            if not os.path.exists(backup_file):
                return False
            
            source = sqlite3.connect(backup_file)
            dest = sqlite3.connect(self.db_name)
            
            with dest:
                source.backup(dest)
            
            source.close()
            dest.close()
            return True
        except Exception as e:
            print(f"Restore failed: {e}")
            return False