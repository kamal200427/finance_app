import unittest
import os
import sqlite3
from datetime import datetime
from unittest.mock import patch
from transactions import TransactionManager
from database import Database

class TestTransactions(unittest.TestCase):
    def setUp(self):
        self.test_db = "test_transactions.db"
        self.db = Database(self.test_db)
        
        # Create a test user
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("testuser", "hash123")
        )
        conn.commit()
        conn.close()
        
        self.transaction_manager = TransactionManager(1)  # user_id = 1
    
    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
    
    def test_get_categories(self):
        categories = self.transaction_manager.get_categories()
        self.assertGreater(len(categories), 0)
        
        income_categories = self.transaction_manager.get_categories('income')
        self.assertGreater(len(income_categories), 0)
        
        expense_categories = self.transaction_manager.get_categories('expense')
        self.assertGreater(len(expense_categories), 0)
    
    @patch('builtins.input')
    def test_add_transaction_income(self, mock_input):
        mock_input.side_effect = [
            'income',  # type
            '1',       # category choice (first income category)
            '100.50',  # amount
            'Test income',  # description
            ''         # date (empty for today)
        ]
        
        result = self.transaction_manager.add_transaction()
        self.assertTrue(result)
    
    @patch('builtins.input')
    def test_add_transaction_expense(self, mock_input):
        mock_input.side_effect = [
            'expense',  # type
            '1',        # category choice (first expense category)
            '50.25',    # amount
            'Test expense',  # description
            '2024-01-15'  # date
        ]
        
        result = self.transaction_manager.add_transaction()
        self.assertTrue(result)
    
    def test_view_transactions(self):
        # First add a transaction
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get a category ID
        cursor.execute("SELECT id FROM categories WHERE type='income' LIMIT 1")
        category_id = cursor.fetchone()[0]
        
        cursor.execute(
            '''INSERT INTO transactions 
            (user_id, category_id, amount, description, date)
            VALUES (?, ?, ?, ?, ?)''',
            (1, category_id, 100.0, 'Test transaction', datetime.now())
        )
        conn.commit()
        conn.close()
        
        # Test viewing transactions
        self.transaction_manager.view_transactions()
    
    def test_view_transactions_empty(self):
        self.transaction_manager.view_transactions()

if __name__ == '__main__':
    unittest.main()