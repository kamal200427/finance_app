import unittest
import os
import sqlite3
from database import Database

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.test_db = "test_database.db"
        self.db = Database(self.test_db)
    
    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
    
    def test_database_creation(self):
        self.assertTrue(os.path.exists(self.test_db))
    
    def test_tables_created(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [table[0] for table in cursor.fetchall()]
        
        expected_tables = ['users', 'categories', 'transactions', 'budgets']
        for table in expected_tables:
            self.assertIn(table, tables)
        
        conn.close()
    
    def test_default_categories(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM categories")
        count = cursor.fetchone()[0]
        self.assertGreater(count, 0)  # Should have default categories
        
        cursor.execute("SELECT name, type FROM categories WHERE type='income'")
        income_categories = cursor.fetchall()
        self.assertGreater(len(income_categories), 0)
        
        cursor.execute("SELECT name, type FROM categories WHERE type='expense'")
        expense_categories = cursor.fetchall()
        self.assertGreater(len(expense_categories), 0)
        
        conn.close()
    
    def test_backup_restore(self):
        # Create some test data
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("testuser", "hash123")
        )
        conn.commit()
        conn.close()
        
        # Test backup
        backup_file = "test_backup.db"
        result = self.db.backup_data(backup_file)
        self.assertTrue(result)
        self.assertTrue(os.path.exists(backup_file))
        
        # Test restore
        result = self.db.restore_data(backup_file)
        self.assertTrue(result)
        
        # Clean up
        if os.path.exists(backup_file):
            os.remove(backup_file)

if __name__ == '__main__':
    unittest.main()