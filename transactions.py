from datetime import datetime
from database import Database

class TransactionManager:
    def __init__(self, user_id):
        self.db = Database()
        self.user_id = user_id
    
    def get_categories(self, transaction_type=None):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if transaction_type:
            cursor.execute(
                "SELECT id, name FROM categories WHERE type = ? ORDER BY name",
                (transaction_type,)
            )
        else:
            cursor.execute("SELECT id, name, type FROM categories ORDER BY type, name")
        
        categories = cursor.fetchall()
        conn.close()
        return categories
    
    def add_transaction(self):
        print("\n=== Add Transaction ===")
        
        # Get transaction type
        transaction_type = input("Type (income/expense): ").lower().strip()
        if transaction_type not in ['income', 'expense']:
            print("Invalid type! Must be 'income' or 'expense'")
            return False
        
        # Show available categories
        categories = self.get_categories(transaction_type)
        if not categories:
            print("No categories available!")
            return False
        
        print("Available categories:")
        for i, (cat_id, cat_name) in enumerate(categories, 1):
            print(f"{i}. {cat_name}")
        
        try:
            cat_choice = int(input("Select category (number): ")) - 1
            if cat_choice < 0 or cat_choice >= len(categories):
                print("Invalid category selection!")
                return False
            
            category_id = categories[cat_choice][0]
        except ValueError:
            print("Please enter a valid number!")
            return False
        
        # Get amount
        try:
            amount = float(input("Amount: "))
            if amount <= 0:
                print("Amount must be positive!")
                return False
        except ValueError:
            print("Please enter a valid amount!")
            return False
        
        description = input("Description (optional): ").strip()
        if not description:
            description = None
        
        # Get date or use current date
        date_input = input("Date (YYYY-MM-DD) or press Enter for today: ").strip()
        if date_input:
            try:
                date = datetime.strptime(date_input, "%Y-%m-%d")
            except ValueError:
                print("Invalid date format! Use YYYY-MM-DD")
                return False
        else:
            date = datetime.now()
        
        # Save transaction
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                '''INSERT INTO transactions 
                (user_id, category_id, amount, description, date)
                VALUES (?, ?, ?, ?, ?)''',
                (self.user_id, category_id, amount, description, date)
            )
            conn.commit()
            print("Transaction added successfully!")
            return True
        except Exception as e:
            print(f"Failed to add transaction: {e}")
            return False
        finally:
            conn.close()
    
    def view_transactions(self, limit=10):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, c.name, c.type, t.amount, t.description, t.date
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.user_id = ?
            ORDER BY t.date DESC
            LIMIT ?
        ''', (self.user_id, limit))
        
        transactions = cursor.fetchall()
        conn.close()
        
        if not transactions:
            print("No transactions found!")
            return
        
        print(f"\n=== Last {len(transactions)} Transactions ===")
        print(f"{'ID':<4} {'Type':<8} {'Category':<15} {'Amount':<10} {'Date':<12} {'Description'}")
        print("-" * 70)
        
        for trans in transactions:
            trans_id, category, trans_type, amount, desc, date = trans
            date_str = datetime.strptime(date, "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
            desc = desc or "N/A"
            print(f"{trans_id:<4} {trans_type:<8} {category:<15} ${amount:<9.2f} {date_str:<12} {desc}")
    
    def update_transaction(self):
        self.view_transactions(20)
        
        try:
            trans_id = int(input("\nEnter transaction ID to update: "))
        except ValueError:
            print("Please enter a valid ID!")
            return False
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Check if transaction exists and belongs to user
        cursor.execute(
            "SELECT id FROM transactions WHERE id = ? AND user_id = ?",
            (trans_id, self.user_id)
        )
        if not cursor.fetchone():
            print("Transaction not found or access denied!")
            conn.close()
            return False
        
        print("Leave field empty to keep current value:")
        
        # Get new values
        try:
            amount_input = input("New amount: ").strip()
            amount = float(amount_input) if amount_input else None
        except ValueError:
            print("Invalid amount!")
            conn.close()
            return False
        
        description = input("New description: ").strip()
        if description == "":
            description = None
        
        # Update transaction
        try:
            if amount is not None:
                cursor.execute(
                    "UPDATE transactions SET amount = ? WHERE id = ?",
                    (amount, trans_id)
                )
            
            if description is not None:
                cursor.execute(
                    "UPDATE transactions SET description = ? WHERE id = ?",
                    (description, trans_id)
                )
            
            conn.commit()
            print("Transaction updated successfully!")
            return True
        except Exception as e:
            print(f"Update failed: {e}")
            return False
        finally:
            conn.close()
    
    def delete_transaction(self):
        self.view_transactions(20)
        
        try:
            trans_id = int(input("\nEnter transaction ID to delete: "))
        except ValueError:
            print("Please enter a valid ID!")
            return False
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Verify ownership
        cursor.execute(
            "SELECT id FROM transactions WHERE id = ? AND user_id = ?",
            (trans_id, self.user_id)
        )
        if not cursor.fetchone():
            print("Transaction not found or access denied!")
            conn.close()
            return False
        
        confirm = input("Are you sure you want to delete this transaction? (y/N): ")
        if confirm.lower() != 'y':
            print("Deletion cancelled!")
            conn.close()
            return False
        
        try:
            cursor.execute("DELETE FROM transactions WHERE id = ?", (trans_id,))
            conn.commit()
            print("Transaction deleted successfully!")
            return True
        except Exception as e:
            print(f"Deletion failed: {e}")
            return False
        finally:
            conn.close()