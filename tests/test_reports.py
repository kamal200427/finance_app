import unittest
import os
import sqlite3
from datetime import datetime
from reports import ReportGenerator
from database import Database

class TestReports(unittest.TestCase):
    def setUp(self):
        self.test_db = "test_reports.db"
        self.db = Database(self.test_db)
        
        # Create a test user
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("testuser", "hash123")
        )
        conn.commit()
        
        # Add some test transactions
        # Get category IDs
        cursor.execute("SELECT id FROM categories WHERE type='income' LIMIT 1")
        income_category = cursor.fetchone()[0]
        
        cursor.execute("SELECT id FROM categories WHERE type='expense' LIMIT 1")
        expense_category = cursor.fetchone()[0]
        
        # Add income transaction
        cursor.execute(
            '''INSERT INTO transactions 
            (user_id, category_id, amount, description, date)
            VALUES (?, ?, ?, ?, ?)''',
            (1, income_category, 1000.0, 'Salary', '2024-01-15')
        )
        
        # Add expense transaction
        cursor.execute(
            '''INSERT INTO transactions 
            (user_id, category_id, amount, description, date)
            VALUES (?, ?, ?, ?, ?)''',
            (1, expense_category, 200.0, 'Food', '2024-01-20')
        )
        
        conn.commit()
        conn.close()
        
        self.report_generator = ReportGenerator(1)  # user_id = 1
    
    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
    
    def test_monthly_report(self):
        report = self.report_generator.get_monthly_report(2024, 1)
        
        self.assertEqual(report['year'], 2024)
        self.assertEqual(report['month'], 1)
        self.assertGreaterEqual(report['total_income'], 1000.0)
        self.assertGreaterEqual(report['total_expenses'], 200.0)
        self.assertGreaterEqual(report['savings'], 800.0)
        self.assertIsInstance(report['expenses_by_category'], list)
    
    def test_yearly_report(self):
        report = self.report_generator.get_yearly_report(2024)
        
        self.assertEqual(report['year'], 2024)
        self.assertGreaterEqual(report['total_income'], 1000.0)
        self.assertGreaterEqual(report['total_expenses'], 200.0)
        self.assertGreaterEqual(report['savings'], 800.0)
        self.assertIsInstance(report['monthly_breakdown'], list)
    
    def test_monthly_report_no_data(self):
        # Test for a month with no transactions
        report = self.report_generator.get_monthly_report(2023, 12)
        
        self.assertEqual(report['total_income'], 0)
        self.assertEqual(report['total_expenses'], 0)
        self.assertEqual(report['savings'], 0)

if __name__ == '__main__':
    unittest.main()