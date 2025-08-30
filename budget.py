from datetime import datetime
from database import Database

class BudgetManager:
    def __init__(self, user_id):
        self.db = Database()
        self.user_id = user_id
    
    def set_budget(self):
        print("\n=== Set Monthly Budget ===")
        
        # Get expense categories
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name FROM categories 
            WHERE type = 'expense' 
            ORDER BY name
        ''')
        
        categories = cursor.fetchall()
        
        if not categories:
            print("No expense categories available!")
            conn.close()
            return False
        
        print("Available categories:")
        for i, (cat_id, cat_name) in enumerate(categories, 1):
            print(f"{i}. {cat_name}")
        
        try:
            cat_choice = int(input("Select category (number): ")) - 1
            if cat_choice < 0 or cat_choice >= len(categories):
                print("Invalid category selection!")
                conn.close()
                return False
            
            category_id = categories[cat_choice][0]
        except ValueError:
            print("Please enter a valid number!")
            conn.close()
            return False
        
        # Get amount
        try:
            amount = float(input("Budget amount: "))
            if amount <= 0:
                print("Amount must be positive!")
                conn.close()
                return False
        except ValueError:
            print("Please enter a valid amount!")
            conn.close()
            return False
        
        # Get month and year
        try:
            month = int(input("Month (1-12, Enter for current): ") or datetime.now().month)
            year = int(input("Year (YYYY, Enter for current): ") or datetime.now().year)
        except ValueError:
            print("Invalid month/year!")
            conn.close()
            return False
        
        # Set budget
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO budgets 
                (user_id, category_id, amount, month, year)
                VALUES (?, ?, ?, ?, ?)
            ''', (self.user_id, category_id, amount, month, year))
            
            conn.commit()
            print("Budget set successfully!")
            return True
        except Exception as e:
            print(f"Failed to set budget: {e}")
            return False
        finally:
            conn.close()
    
    def view_budgets(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.month, b.year, c.name, b.amount
            FROM budgets b
            JOIN categories c ON b.category_id = c.id
            WHERE b.user_id = ?
            ORDER BY b.year DESC, b.month DESC, c.name
        ''', (self.user_id,))
        
        budgets = cursor.fetchall()
        conn.close()
        
        if not budgets:
            print("No budgets set!")
            return
        
        print("\n=== Your Budgets ===")
        for month, year, category, amount in budgets:
            print(f"{year}-{month:02d}: {category} - ${amount:.2f}")
    
    def check_budget_alerts(self):
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get budgets for current month
        cursor.execute('''
            SELECT b.category_id, c.name, b.amount
            FROM budgets b
            JOIN categories c ON b.category_id = c.id
            WHERE b.user_id = ? AND b.month = ? AND b.year = ?
        ''', (self.user_id, current_month, current_year))
        
        budgets = cursor.fetchall()
        
        alerts = []
        
        for category_id, category_name, budget_amount in budgets:
            # Get actual spending for this category
            cursor.execute('''
                SELECT COALESCE(SUM(t.amount), 0)
                FROM transactions t
                WHERE t.user_id = ? AND t.category_id = ?
                AND strftime('%m', t.date) = ? AND strftime('%Y', t.date) = ?
            ''', (self.user_id, category_id, f"{current_month:02d}", str(current_year)))
            
            actual_spending = cursor.fetchone()[0]
            
            if actual_spending > budget_amount:
                alerts.append({
                    'category': category_name,
                    'budget': budget_amount,
                    'actual': actual_spending,
                    'overage': actual_spending - budget_amount
                })
        
        conn.close()
        
        if alerts:
            print("\n⚠️  Budget Alerts ⚠️")
            for alert in alerts:
                print(f"{alert['category']}: Budget ${alert['budget']:.2f}, "
                      f"Actual ${alert['actual']:.2f} "
                      f"(Over by ${alert['overage']:.2f})")
        else:
            print("\nNo budget alerts! You're within your budgets.")
        
        return alerts