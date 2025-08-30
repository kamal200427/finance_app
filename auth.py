import hashlib
import getpass
from database import Database

class AuthManager:
    def __init__(self):
        self.db = Database()
        self.current_user = None
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register(self):
        print("\n=== User Registration ===")
        username = input("Enter username: ").strip()
        
        if not username:
            print("Username cannot be empty!")
            return False
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Check if username exists
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            print("Username already exists!")
            conn.close()
            return False
        
        password = getpass.getpass("Enter password: ")
        if len(password) < 6:
            print("Password must be at least 6 characters long!")
            conn.close()
            return False
        
        password_hash = self.hash_password(password)
        
        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )
            conn.commit()
            print("Registration successful!")
            return True
        except Exception as e:
            print(f"Registration failed: {e}")
            return False
        finally:
            conn.close()
    
    def login(self):
        print("\n=== User Login ===")
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id, password_hash FROM users WHERE username = ?",
            (username,)
        )
        user = cursor.fetchone()
        conn.close()
        
        if user and user[1] == self.hash_password(password):
            self.current_user = user[0]
            print("Login successful!")
            return True
        else:
            print("Invalid username or password!")
            return False
    
    def logout(self):
        self.current_user = None
        print("Logged out successfully!")
    
    def is_authenticated(self):
        return self.current_user is not None
    
    def get_current_user_id(self):
        return self.current_user