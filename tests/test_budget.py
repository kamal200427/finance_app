import unittest
import os
import sqlite3
from datetime import datetime
from unittest.mock import patch
from budget import BudgetManager
from database import Database

class TestBudget(unittest.TestCase):
    def setUp(self):
        self.test_db = "test_budget.db"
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
        
        self.budget_manager = BudgetManager(1)  # user_id = 1
    
    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
    
    @patch('builtins.input')
    def test_set_budget(self, mock_input):
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        mock_input.side_effect = [
            '1',       # category choice
            '500.00',  # amount
            str(current_month),  # month
            str(current_year)    # year
        ]
        
        result = self.budget_manager.set_budget()
        self.assertTrue(result)
    
    def test_view_budgets_empty(self):
        self.budget_manager.view_budgets()
    
    def test_view_budgets_with_data(self):
        # First set a budget
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get an expense category ID
        cursor.execute("SELECT id FROM categories WHERE type='expense' LIMIT 1")
        category_id = cursor.fetchone()[0]
        
        cursor.execute(
            '''INSERT INTO budgets 
            (user_id, category_id, amount, month, year)
            VALUES (?, ?, ?, ?, ?)''',
            (1, category_id, 300.0, 1, 2024)
        )
        conn.commit()
        conn.close()
        
        self.budget_manager.view_budgets()
    
    def test_check_budget_alerts_no_alerts(self):
        alerts = self.budget_manager.check_budget_alerts()
        self.assertEqual(len(alerts), 0)
    
    def test_check_budget_alerts_with_alerts(self):
        # Set up test data: budget and exceeding transaction
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        # Get an expense category ID
        cursor.execute("SELECT id FROM categories WHERE type='expense' LIMIT 1")
        category_id = cursor.fetchone()[0]
        cursor.execute("SELECT name FROM categories WHERE id = ?", (category_id,))
        category_name = cursor.fetchone()[0]
        
        # Set budget
        cursor.execute(
            '''INSERT INTO budgets 
            (user_id, category_id, amount, month, year)
            VALUES (?, ?, ?, ?, ?)''',
            (1, category_id, 100.0, current_month, current_year)
        )
        
        # Add transaction that exceeds budget
        cursor.execute(
            '''INSERT INTO transactions 
            (user_id, category_id, amount, description, date)
            VALUES (?, ?, ?, ?, ?)''',
            (1, category_id, 150.0, 'Over budget', datetime.now())
        )
        
        conn.commit()
        conn.close()
        
        alerts = self.budget_manager.check_budget_alerts()
        self.assertGreater(len(alerts), 0)
        
        # Verify alert content
        alert = alerts[0]
        self.assertEqual(alert['category'], category_name)
        self.assertEqual(alert['budget'], 100.0)
        self.assertEqual(alert['actual'], 150.0)
        self.assertEqual(alert['overage'], 50.0)

if __name__ == '__main__':
    unittest.main()