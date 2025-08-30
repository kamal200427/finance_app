import os
import sqlite3
from datetime import datetime
from database import Database

class ReportGenerator:
    def __init__(self, user_id):
        self.db = Database()
        self.user_id = user_id
    
    def get_monthly_report(self, year=None, month=None):
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get income
        cursor.execute('''
            SELECT COALESCE(SUM(t.amount), 0)
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.user_id = ? AND c.type = 'income'
            AND strftime('%Y', t.date) = ? AND strftime('%m', t.date) = ?
        ''', (self.user_id, str(year), f"{month:02d}"))
        
        total_income = cursor.fetchone()[0]
        
        # Get expenses
        cursor.execute('''
            SELECT COALESCE(SUM(t.amount), 0)
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.user_id = ? AND c.type = 'expense'
            AND strftime('%Y', t.date) = ? AND strftime('%m', t.date) = ?
        ''', (self.user_id, str(year), f"{month:02d}"))
        
        total_expenses = cursor.fetchone()[0]
        
        # Get expenses by category
        cursor.execute('''
            SELECT c.name, SUM(t.amount)
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.user_id = ? AND c.type = 'expense'
            AND strftime('%Y', t.date) = ? AND strftime('%m', t.date) = ?
            GROUP BY c.name
            ORDER BY SUM(t.amount) DESC
        ''', (self.user_id, str(year), f"{month:02d}"))
        
        expenses_by_category = cursor.fetchall()
        
        conn.close()
        
        savings = total_income - total_expenses
        
        return {
            'year': year,
            'month': month,
            'total_income': total_income,
            'total_expenses': total_expenses,
            'savings': savings,
            'expenses_by_category': expenses_by_category
        }
    
    def get_yearly_report(self, year=None):
        if year is None:
            year = datetime.now().year
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get monthly breakdown
        cursor.execute('''
            SELECT 
                strftime('%m', t.date) as month,
                SUM(CASE WHEN c.type = 'income' THEN t.amount ELSE 0 END) as income,
                SUM(CASE WHEN c.type = 'expense' THEN t.amount ELSE 0 END) as expense
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.user_id = ? AND strftime('%Y', t.date) = ?
            GROUP BY month
            ORDER BY month
        ''', (self.user_id, str(year)))
        
        monthly_data = cursor.fetchall()
        
        # Get yearly totals
        cursor.execute('''
            SELECT 
                SUM(CASE WHEN c.type = 'income' THEN t.amount ELSE 0 END),
                SUM(CASE WHEN c.type = 'expense' THEN t.amount ELSE 0 END)
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.user_id = ? AND strftime('%Y', t.date) = ?
        ''', (self.user_id, str(year)))
        
        yearly_totals = cursor.fetchone()
        total_income = yearly_totals[0] or 0
        total_expenses = yearly_totals[1] or 0
        savings = total_income - total_expenses
        
        conn.close()
        
        return {
            'year': year,
            'total_income': total_income,
            'total_expenses': total_expenses,
            'savings': savings,
            'monthly_breakdown': monthly_data
        }
    
    def display_monthly_report(self):
        try:
            year = int(input("Enter year (YYYY): "))
            month = int(input("Enter month (1-12): "))
        except ValueError:
            print("Invalid input! Using current month...")
            year = datetime.now().year
            month = datetime.now().month
        
        report = self.get_monthly_report(year, month)
        
        print(f"\n=== Monthly Report for {month}/{year} ===")
        print(f"Income: ${report['total_income']:.2f}")
        print(f"Expenses: ${report['total_expenses']:.2f}")
        print(f"Savings: ${report['savings']:.2f}")
        
        if report['expenses_by_category']:
            print("\nExpenses by Category:")
            for category, amount in report['expenses_by_category']:
                print(f"  {category}: ${amount:.2f}")
    
    def display_yearly_report(self):
        try:
            year = int(input("Enter year (YYYY): "))
        except ValueError:
            print("Invalid input! Using current year...")
            year = datetime.now().year
        
        report = self.get_yearly_report(year)
        
        print(f"\n=== Yearly Report for {year} ===")
        print(f"Total Income: ${report['total_income']:.2f}")
        print(f"Total Expenses: ${report['total_expenses']:.2f}")
        print(f"Total Savings: ${report['savings']:.2f}")
        
        if report['monthly_breakdown']:
            print("\nMonthly Breakdown:")
            for month, income, expense in report['monthly_breakdown']:
                monthly_savings = income - expense
                print(f"  {int(month):02d}: Income=${income:.2f}, Expense=${expense:.2f}, Savings=${monthly_savings:.2f}")

    # NEW: Web Report Generation Methods
    def generate_html_report(self, report_type, year=None, month=None):
        """Generate HTML report using template files"""
        if report_type == 'monthly':
            if year is None:
                year = datetime.now().year
            if month is None:
                month = datetime.now().month
            
            report_data = self.get_monthly_report(year, month)
            template_file = 'templates/monthly_report.html'
            filename = f"monthly_report_{year}_{month:02d}.html"
            
        elif report_type == 'yearly':
            if year is None:
                year = datetime.now().year
            
            report_data = self.get_yearly_report(year)
            template_file = 'templates/yearly_report.html'
            filename = f"yearly_report_{year}.html"
            
        else:
            return None
        
        # Read HTML template
        try:
            with open(template_file, 'r', encoding='utf-8') as f:
                html_template = f.read()
        except FileNotFoundError:
            print(f"❌ Template file not found: {template_file}")
            return None
        
        # Replace placeholders with actual data
        html_content = html_template
        html_content = html_content.replace('{{ year }}', str(year))
        html_content = html_content.replace('{{ current_date }}', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        if report_type == 'monthly':
            html_content = html_content.replace('{{ month }}', str(month))
            html_content = html_content.replace('{{ month_name }}', datetime(year, month, 1).strftime('%B'))
            html_content = html_content.replace('{{ total_income }}', f"{report_data['total_income']:,.2f}")
            html_content = html_content.replace('{{ total_expenses }}', f"{report_data['total_expenses']:,.2f}")
            html_content = html_content.replace('{{ savings }}', f"{report_data['savings']:,.2f}")
            
            # Generate expenses table rows
            expenses_rows = ''
            for category, amount in report_data['expenses_by_category']:
                percentage = (amount / report_data['total_expenses'] * 100) if report_data['total_expenses'] > 0 else 0
                expenses_rows += f'''
                <tr>
                    <td>{category}</td>
                    <td>${amount:,.2f}</td>
                    <td>{percentage:.1f}%</td>
                </tr>'''
            html_content = html_content.replace('{{ expenses_rows }}', expenses_rows)
        
        elif report_type == 'yearly':
            html_content = html_content.replace('{{ total_income }}', f"{report_data['total_income']:,.2f}")
            html_content = html_content.replace('{{ total_expenses }}', f"{report_data['total_expenses']:,.2f}")
            html_content = html_content.replace('{{ savings }}', f"{report_data['savings']:,.2f}")
            
            # Generate monthly breakdown (simplified)
            monthly_rows = ''
            for month_num, income, expense in report_data['monthly_breakdown']:
                savings = income - expense
                monthly_rows += f'''
                <tr>
                    <td>{datetime(2000, int(month_num), 1).strftime('%B')}</td>
                    <td>${income:,.2f}</td>
                    <td>${expense:,.2f}</td>
                    <td style="color: {'green' if savings >= 0 else 'red'}">${savings:,.2f}</td>
                </tr>'''
            html_content = html_content.replace('{{ monthly_rows }}', monthly_rows)
        
        # Save generated HTML file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filename

    def generate_dashboard(self, year=None):
        """Generate comprehensive dashboard HTML report"""
        if year is None:
            year = datetime.now().year
        
        # Get report data
        yearly_report = self.get_yearly_report(year)
        monthly_report = self.get_monthly_report(year, datetime.now().month)
        
        # Calculate savings rate
        savings_rate = (yearly_report['savings'] / yearly_report['total_income'] * 100) if yearly_report['total_income'] > 0 else 0
        
        # Read dashboard template
        try:
            with open('templates/dashboard.html', 'r', encoding='utf-8') as f:
                html_template = f.read()
        except FileNotFoundError:
            print("❌ Dashboard template not found!")
            return None
        
        # Replace placeholders
        html_content = html_template
        html_content = html_content.replace('{{ year }}', str(year))
        html_content = html_content.replace('{{ total_income }}', f"{yearly_report['total_income']:,.2f}")
        html_content = html_content.replace('{{ total_expenses }}', f"{yearly_report['total_expenses']:,.2f}")
        html_content = html_content.replace('{{ savings }}', f"{yearly_report['savings']:,.2f}")
        html_content = html_content.replace('{{ savings_rate }}', f"{savings_rate:.1f}")
        html_content = html_content.replace('{{ current_date }}', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Save generated HTML file
        filename = f"financial_dashboard_{year}.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filename