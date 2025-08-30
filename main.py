import sys
from auth import AuthManager
from transactions import TransactionManager
from reports import ReportGenerator
from budget import BudgetManager
from database import Database

class FinanceApp:
    def __init__(self):
        self.auth = AuthManager()
        self.db = Database()
    
    def display_welcome(self):
        print("\n" + "="*60)
        print("💰 PERSONAL FINANCE MANAGEMENT APPLICATION 💰")
        print("="*60)
        print("Track your income, expenses, and achieve your financial goals!")
        print("="*60)
    
    def main_menu(self):
        while True:
            self.display_welcome()
            
            if not self.auth.is_authenticated():
                print("1. Register New Account")
                print("2. Login to Existing Account")
                print("3. Exit Application")
                print("-" * 40)
                
                choice = input("Enter your choice (1-3): ").strip()
                
                if choice == '1':
                    self.auth.register()
                elif choice == '2':
                    if self.auth.login():
                        self.user_menu()
                elif choice == '3':
                    print("\nThank you for using the Finance App! Goodbye! 👋")
                    sys.exit()
                else:
                    print("❌ Invalid choice! Please try again.")
            else:
                self.user_menu()
    
    def web_report_menu(self):
        user_id = self.auth.get_current_user_id()
        report_generator = ReportGenerator(user_id)
        
        while True:
            print("\n" + "="*50)
            print("🌐 WEB REPORT GENERATOR")
            print("="*50)
            print("1. 📅 Generate Monthly HTML Report")
            print("2. 📊 Generate Yearly HTML Report")
            print("3. 📈 Generate Dashboard Report")
            print("4. 🔙 Back to Main Menu")
            
            choice = input("Enter your choice (1-4): ").strip()
            
            if choice == '1':
                try:
                    year = int(input("Enter year (YYYY): "))
                    month = int(input("Enter month (1-12): "))
                    if 1 <= month <= 12:
                        filename = report_generator.generate_html_report('monthly', year, month)
                        if filename:
                            print(f"✅ HTML report generated: {filename}")
                            print("📂 Open this file in your web browser!")
                        else:
                            print("❌ Failed to generate report! Check if template exists.")
                    else:
                        print("❌ Month must be between 1 and 12!")
                except ValueError:
                    print("❌ Please enter valid numbers!")
            
            elif choice == '2':
                try:
                    year = int(input("Enter year (YYYY): "))
                    filename = report_generator.generate_html_report('yearly', year)
                    if filename:
                        print(f"✅ HTML report generated: {filename}")
                        print("📂 Open in web browser to view!")
                    else:
                        print("❌ Failed to generate report! Check if template exists.")
                except ValueError:
                    print("❌ Please enter a valid year!")
            
            elif choice == '3':
                try:
                    year = int(input("Enter year for dashboard (YYYY): "))
                    filename = report_generator.generate_dashboard(year)
                    if filename:
                        print(f"✅ Dashboard generated: {filename}")
                        print("📂 Open in web browser to view your financial dashboard!")
                    else:
                        print("❌ Failed to generate dashboard! Check if template exists.")
                except ValueError:
                    print("❌ Please enter a valid year!")
            
            elif choice == '4':
                break
            
            else:
                print("❌ Invalid choice!")
            
            input("\nPress Enter to continue...")
    
    def user_menu(self):
        user_id = self.auth.get_current_user_id()
        transaction_manager = TransactionManager(user_id)
        report_generator = ReportGenerator(user_id)
        budget_manager = BudgetManager(user_id)
        
        while self.auth.is_authenticated():
            print("\n" + "="*50)
            print("📊 MAIN MENU")
            print("="*50)
            print("1. ➕ Add New Transaction")
            print("2. 👀 View Recent Transactions")
            print("3. ✏️ Update Transaction")
            print("4. 🗑️ Delete Transaction")
            print("5. 📅 Monthly Financial Report")
            print("6. 📊 Yearly Financial Report")
            print("7. 💰 Set Monthly Budget")
            print("8. 👁️ View My Budgets")
            print("9. ⚠️ Check Budget Alerts")
            print("10. 🌐 Generate Web Report")  # NEW OPTION
            print("11. 💾 Backup My Data")
            print("12. 🔄 Restore Data from Backup")
            print("13. 👤 Logout")
            print("14. 🚪 Exit Application")
            
            choice = input("Enter your choice (1-14): ").strip()
            
            if choice == '1':
                transaction_manager.add_transaction()
            elif choice == '2':
                limit = input("How many transactions to show? (Enter for 10): ").strip()
                try:
                    limit = int(limit) if limit else 10
                    transaction_manager.view_transactions(limit)
                except ValueError:
                    print("❌ Invalid number! Showing 10 transactions.")
                    transaction_manager.view_transactions(10)
            elif choice == '3':
                transaction_manager.update_transaction()
            elif choice == '4':
                transaction_manager.delete_transaction()
            elif choice == '5':
                report_generator.display_monthly_report()
            elif choice == '6':
                report_generator.display_yearly_report()
            elif choice == '7':
                budget_manager.set_budget()
            elif choice == '8':
                budget_manager.view_budgets()
            elif choice == '9':
                budget_manager.check_budget_alerts()
            elif choice == '10':  # NEW: Web report option
                self.web_report_menu()
            elif choice == '11':
                backup_file = input("Backup filename (press Enter for auto-name): ").strip()
                if not backup_file:
                    backup_file = None
                if self.db.backup_data(backup_file):
                    print("✅ Backup completed successfully!")
                else:
                    print("❌ Backup failed!")
            elif choice == '12':
                backup_file = input("Enter backup filename: ").strip()
                if self.db.restore_data(backup_file):
                    print("✅ Restore completed successfully!")
                else:
                    print("❌ Restore failed! File not found or invalid.")
            elif choice == '13':
                self.auth.logout()
                print("👋 Logged out successfully!")
                return
            elif choice == '14':
                print("\nThank you for using the Finance App! Goodbye! 👋")
                sys.exit()
            else:
                print("❌ Invalid choice! Please try again.")
            
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    app = FinanceApp()
    app.main_menu()