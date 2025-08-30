import unittest
import os
import sqlite3
from unittest.mock import patch, MagicMock
from auth import AuthManager
from database import Database

class TestAuth(unittest.TestCase):
    def setUp(self):
        # Use test database
        self.test_db = "test_finance.db"
        self.db = Database(self.test_db)
        self.auth = AuthManager()
        self.auth.db = self.db
    
    def tearDown(self):
        # Clean up test database
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
    
    def test_hash_password(self):
        password = "test123"
        hashed = self.auth.hash_password(password)
        self.assertEqual(len(hashed), 64)  # SHA256 hash length
        self.assertEqual(hashed, self.auth.hash_password(password))
    
    @patch('builtins.input')
    @patch('getpass.getpass')
    def test_register_success(self, mock_getpass, mock_input):
        mock_input.side_effect = ["testuser"]
        mock_getpass.return_value = "test123"
        
        result = self.auth.register()
        self.assertTrue(result)
    
    @patch('builtins.input')
    @patch('getpass.getpass')
    def test_register_existing_user(self, mock_getpass, mock_input):
        # First create a user
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("existinguser", "hash123")
        )
        conn.commit()
        conn.close()
        
        mock_input.side_effect = ["existinguser"]
        mock_getpass.return_value = "test123"
        
        result = self.auth.register()
        self.assertFalse(result)
    
    @patch('builtins.input')
    @patch('getpass.getpass')
    def test_login_success(self, mock_getpass, mock_input):
        # First create a user
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("testuser", self.auth.hash_password("test123"))
        )
        conn.commit()
        conn.close()
        
        mock_input.side_effect = ["testuser"]
        mock_getpass.return_value = "test123"
        
        result = self.auth.login()
        self.assertTrue(result)
        self.assertEqual(self.auth.current_user, 1)
    
    @patch('builtins.input')
    @patch('getpass.getpass')
    def test_login_failure(self, mock_getpass, mock_input):
        mock_input.side_effect = ["nonexistent"]
        mock_getpass.return_value = "wrongpass"
        
        result = self.auth.login()
        self.assertFalse(result)
        self.assertIsNone(self.auth.current_user)
    
    def test_logout(self):
        self.auth.current_user = 1
        self.auth.logout()
        self.assertIsNone(self.auth.current_user)
    
    def test_is_authenticated(self):
        self.auth.current_user = None
        self.assertFalse(self.auth.is_authenticated())
        
        self.auth.current_user = 1
        self.assertTrue(self.auth.is_authenticated())

if __name__ == '__main__':
    unittest.main()