import tkinter as tk
from tkinter import messagebox
import json
import os
import subprocess
from datetime import datetime

# File to store the bank data
BANK_DATA_FILE = 'bank_data.json'
ACTIVITY_LOG_FILE = 'bank_activity_log.txt'
TRANSACTION_LOG_FILE = 'transaction_history.txt'

# Initialize bank data file if it doesn't exist
if not os.path.exists(BANK_DATA_FILE):
    with open(BANK_DATA_FILE, 'w') as f:
        json.dump({'users': {}, 'transactions': []}, f)

class BankSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Bank Management System")
        self.current_user = None

        self.show_login_page()

    def log_activity(self, activity):
        """ Log user activity to the activity log file with timestamp """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(ACTIVITY_LOG_FILE, 'a') as f:
            f.write(f"{timestamp} - {activity}\n")

    def log_transaction(self, user, action, amount):
        """ Log transactions with date and time """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        transaction = f"{timestamp} - {user} - {action}: ${amount}\n"
        
        # Save to the transaction log file
        with open(TRANSACTION_LOG_FILE, 'a') as f:
            f.write(transaction)

        # Also save to the bank data (JSON)
        with open(BANK_DATA_FILE, 'r') as f:
            data = json.load(f)
        
        data['transactions'].append({'user': user, 'action': action, 'amount': amount, 'timestamp': timestamp})

        with open(BANK_DATA_FILE, 'w') as f:
            json.dump(data, f)

    def show_login_page(self):
        """ Display login page """
        self.clear_frame()

        tk.Label(self.root, text="Login").pack()
        tk.Label(self.root, text="Username").pack()
        self.username_entry = tk.Entry(self.root)
        self.username_entry.pack()

        tk.Label(self.root, text="Password").pack()
        self.password_entry = tk.Entry(self.root, show="*")
        self.password_entry.pack()

        tk.Button(self.root, text="Login", command=self.login).pack()
        tk.Button(self.root, text="Register", command=self.show_register_page).pack()

        # Admin-only button to view activity logs
        tk.Button(self.root, text="View Activity Log (Admin)", command=self.view_activity_log).pack()

    def show_register_page(self):
        """ Display account registration page """
        self.clear_frame()

        tk.Label(self.root, text="Register").pack()
        tk.Label(self.root, text="Username").pack()
        self.username_entry = tk.Entry(self.root)
        self.username_entry.pack()

        tk.Label(self.root, text="Password").pack()
        self.password_entry = tk.Entry(self.root, show="*")
        self.password_entry.pack()

        tk.Button(self.root, text="Create Account", command=self.create_account).pack()
        tk.Button(self.root, text="Back to Login", command=self.show_login_page).pack()

    def create_account(self):
        """ Create a new user account """
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Username and password cannot be empty!")
            return

        with open(BANK_DATA_FILE, 'r') as f:
            data = json.load(f)

        if username in data['users']:
            messagebox.showerror("Error", "Username already exists!")
            return

        # Save the new user
        data['users'][username] = {'password': password, 'balance': 0}
        with open(BANK_DATA_FILE, 'w') as f:
            json.dump(data, f)

        # Log the registration
        self.log_activity(f"User registered: {username}")

        messagebox.showinfo("Success", "Account created successfully!")
        self.show_login_page()

    def login(self):
        """ Handle user login """
        username = self.username_entry.get()
        password = self.password_entry.get()

        with open(BANK_DATA_FILE, 'r') as f:
            data = json.load(f)

        if username in data['users'] and data['users'][username]['password'] == password:
            self.current_user = username
            self.log_activity(f"User logged in: {username}")
            self.show_dashboard()
        else:
            self.log_activity(f"Failed login attempt for username: {username}")
            messagebox.showerror("Error", "Invalid username or password")

    def show_dashboard(self):
        """ Display the user dashboard after login """
        self.clear_frame()

        tk.Label(self.root, text=f"Welcome, {self.current_user}!").pack()

        tk.Button(self.root, text="Deposit", command=self.deposit).pack()
        tk.Button(self.root, text="Withdraw", command=self.withdraw).pack()
        tk.Button(self.root, text="Transaction History", command=self.view_transaction_history).pack()
        tk.Button(self.root, text="Delete Account", command=self.delete_account).pack()
        tk.Button(self.root, text="Logout", command=self.logout).pack()

    def deposit(self):
        """ Handle deposit action """
        self.clear_frame()

        tk.Label(self.root, text="Deposit Amount").pack()
        self.amount_entry = tk.Entry(self.root)
        self.amount_entry.pack()

        tk.Button(self.root, text="Deposit", command=self.process_deposit).pack()
        tk.Button(self.root, text="Back", command=self.show_dashboard).pack()

    def process_deposit(self):
        """ Process the deposit """
        amount = self.amount_entry.get()
        if not amount.isdigit() or int(amount) <= 0:
            messagebox.showerror("Error", "Invalid deposit amount")
            return

        amount = int(amount)

        # Log the deposit in transaction history
        self.log_transaction(self.current_user, "Deposit", amount)

        with open(BANK_DATA_FILE, 'r') as f:
            data = json.load(f)

        # Update the user's balance
        data['users'][self.current_user]['balance'] += amount

        with open(BANK_DATA_FILE, 'w') as f:
            json.dump(data, f)

        messagebox.showinfo("Success", f"Deposited ${amount}")
        self.show_dashboard()

    def withdraw(self):
        """ Handle withdraw action """
        self.clear_frame()

        tk.Label(self.root, text="Withdraw Amount").pack()
        self.amount_entry = tk.Entry(self.root)
        self.amount_entry.pack()

        tk.Button(self.root, text="Withdraw", command=self.process_withdraw).pack()
        tk.Button(self.root, text="Back", command=self.show_dashboard).pack()

    def process_withdraw(self):
        """ Process the withdrawal """
        amount = self.amount_entry.get()
        if not amount.isdigit() or int(amount) <= 0:
            messagebox.showerror("Error", "Invalid withdrawal amount")
            return

        amount = int(amount)

        with open(BANK_DATA_FILE, 'r') as f:
            data = json.load(f)

        if data['users'][self.current_user]['balance'] < amount:
            messagebox.showerror("Error", "Insufficient balance")
            return

        # Log the withdrawal in transaction history
        self.log_transaction(self.current_user, "Withdraw", amount)

        # Update the user's balance
        data['users'][self.current_user]['balance'] -= amount

        with open(BANK_DATA_FILE, 'w') as f:
            json.dump(data, f)

        messagebox.showinfo("Success", f"Withdrew ${amount}")
        self.show_dashboard()

    def view_transaction_history(self):
        """ Open the transaction history text file """
        if not os.path.exists(TRANSACTION_LOG_FILE):
            messagebox.showinfo("Transaction History", "No transaction history found!")
            return

        subprocess.Popen(['notepad.exe', TRANSACTION_LOG_FILE])  # Opens the file in Notepad (for Windows)

    def delete_account(self):
        """ Delete the logged-in user's account """
        with open(BANK_DATA_FILE, 'r') as f:
            data = json.load(f)

        if messagebox.askyesno("Confirm", "Are you sure you want to delete your account?"):
            self.log_activity(f"User deleted account: {self.current_user}")
            del data['users'][self.current_user]
            data['transactions'] = [txn for txn in data['transactions'] if txn['user'] != self.current_user]

            with open(BANK_DATA_FILE, 'w') as f:
                json.dump(data, f)

            messagebox.showinfo("Deleted", "Your account has been deleted.")
            self.logout()

    def logout(self):
        """ Logout the current user """
        self.current_user = None
        self.show_login_page()

    def view_activity_log(self):
        """ Open the activity log text file (Admin function) """
        if not os.path.exists(ACTIVITY_LOG_FILE):
            messagebox.showinfo("Activity Log", "No activity log found!")
            return

        subprocess.Popen(['notepad.exe', ACTIVITY_LOG_FILE])  # Opens the file in Notepad (for Windows)

    def clear_frame(self):
        """ Clear all the widgets in the current frame """
        for widget in self.root.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = BankSystem(root)
    root.geometry("400x400")
    root.mainloop()
