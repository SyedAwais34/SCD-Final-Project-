import json
import random
import string
from pathlib import Path
from datetime import date, timedelta, datetime
import tkinter as tk
from tkinter import ttk, messagebox

# =========================================
# LIBRARY MANAGEMENT SYSTEM
# =========================================

class Library:

    users_file = "users.json"
    books_file = "books.json"

    users = []
    books = []

    # -------------------------------------
    # LOAD USERS
    # -------------------------------------
    try:
        if Path(users_file).exists():
            with open(users_file, "r") as f:
                users = json.load(f)
        else:
            with open(users_file, "w") as f:
                json.dump([], f)

    except Exception as e:
        print(f"Error Loading Users: {e}")

    # -------------------------------------
    # LOAD BOOKS
    # -------------------------------------
    try:
        if Path(books_file).exists():
            with open(books_file, "r") as f:
                books = json.load(f)
        else:
            with open(books_file, "w") as f:
                json.dump([], f)

    except Exception as e:
        print(f"Error Loading Books: {e}")

    # -------------------------------------
    # SAVE USERS
    # -------------------------------------
    @classmethod
    def save_users(cls):
        with open(cls.users_file, "w") as f:
            json.dump(cls.users, f, indent=4)

    # -------------------------------------
    # SAVE BOOKS
    # -------------------------------------
    @classmethod
    def save_books(cls):
        with open(cls.books_file, "w") as f:
            json.dump(cls.books, f, indent=4)

    # -------------------------------------
    # GENERATE ACCOUNT NUMBER
    # -------------------------------------
    @classmethod
    def generate_account_number(cls):

        alpha = random.choices(string.ascii_letters, k=3)
        nums = random.choices(string.digits, k=3)
        special = random.choices("@#$%&*", k=1)

        acc = alpha + nums + special

        random.shuffle(acc)

        return "".join(acc)

    # -------------------------------------
    # CREATE ACCOUNT
    # -------------------------------------
    def create_account(self, name, age, email, password):

        try:

            age = int(age)

            if age < 12:
                return "Age must be greater than 12"

            if len(password) < 8:
                return "Password must be at least 8 characters"

            for user in Library.users:
                if user["email"] == email:
                    return "Email already exists"

            account = {
                "name": name,
                "age": age,
                "email": email,
                "password": password,
                "accountNo": Library.generate_account_number(),
                "balance": 0,
                "borrow_book": []
            }

            Library.users.append(account)

            Library.save_users()

            return f"""
Account Created Successfully

Account Number:
{account['accountNo']}
"""

        except Exception as e:
            return f"Error: {e}"

    # -------------------------------------
    # LOGIN
    # -------------------------------------
    def login(self, account, password):

        for user in Library.users:

            if (
                user["accountNo"] == account
                and user["password"] == password
            ):
                return user

        return None

    # -------------------------------------
    # ADD BOOK
    # -------------------------------------
    def add_book(self, book_id, name, author, price, quantity):

        try:

            book_id = int(book_id)
            price = int(price)
            quantity = int(quantity)

            for book in Library.books:
                if book["book_id"] == book_id:
                    return "Book ID already exists"

            new_book = {
                "book_id": book_id,
                "book_name": name,
                "book_author": author,
                "book_price": price,
                "book_quantity": quantity
            }

            Library.books.append(new_book)

            Library.save_books()

            return "Book Added Successfully"

        except Exception as e:
            return f"Error: {e}"

    # -------------------------------------
    # REMOVE BOOK
    # -------------------------------------
    def remove_book(self, book_id):

        try:

            book_id = int(book_id)

            for book in Library.books:

                if book["book_id"] == book_id:

                    Library.books.remove(book)

                    Library.save_books()

                    return "Book Removed Successfully"

            return "Book Not Found"

        except Exception as e:
            return f"Error: {e}"

    # -------------------------------------
    # UPDATE BOOK
    # -------------------------------------
    def update_book(
        self,
        book_id,
        name,
        author,
        price,
        quantity
    ):

        try:

            book_id = int(book_id)

            for book in Library.books:

                if book["book_id"] == book_id:

                    if name:
                        book["book_name"] = name

                    if author:
                        book["book_author"] = author

                    if price:
                        book["book_price"] = int(price)

                    if quantity:
                        book["book_quantity"] = int(quantity)

                    Library.save_books()

                    return "Book Updated Successfully"

            return "Book Not Found"

        except Exception as e:
            return f"Error: {e}"

    # -------------------------------------
    # REMOVE USER
    # -------------------------------------
    def remove_user(self, email):

        for user in Library.users:

            if user["email"] == email:

                Library.users.remove(user)

                Library.save_users()

                return "User Removed Successfully"

        return "User Not Found"

    # -------------------------------------
    # DEPOSIT MONEY
    # -------------------------------------
    def deposit(self, current_user, amount):

        try:

            amount = int(amount)

            if amount <= 0 or amount > 10000:
                return "Invalid Amount"

            current_user["balance"] += amount

            Library.save_users()

            return "Money Deposited Successfully"

        except Exception as e:
            return f"Error: {e}"

    # -------------------------------------
    # BORROW BOOK
    # -------------------------------------
    def borrow_book(self, current_user, book_id, days):

        try:

            book_id = int(book_id)
            days = int(days)

            for book in Library.books:

                if book["book_id"] == book_id:

                    if book["book_quantity"] <= 0:
                        return "Book Not Available"

                    total = days * book["book_price"]

                    if current_user["balance"] < total:
                        return "Insufficient Balance"

                    borrow_date = datetime.now().date()
                    due_date = borrow_date + timedelta(days=days)

                    current_user["borrow_book"].append({

                        "book_id": book_id,
                        "borrow_date": str(borrow_date),
                        "due_date": str(due_date),
                        "days": days,
                        "total": total
                    })

                    current_user["balance"] -= total

                    book["book_quantity"] -= 1

                    Library.save_books()
                    Library.save_users()

                    return f"""
Book Borrowed Successfully

Borrow Date: {borrow_date}
Due Date: {due_date}
Total Cost: {total}
"""

            return "Book Not Found"

        except Exception as e:
            return f"Error: {e}"

    # -------------------------------------
    # RETURN BOOK
    # -------------------------------------
    def return_book(self, current_user, book_id):

        try:

            book_id = int(book_id)

            for book in Library.books:

                if book["book_id"] == book_id:

                    for borrowed in current_user["borrow_book"]:

                        if borrowed["book_id"] == book_id:

                            today = date.today()

                            due_date = datetime.strptime(
                                borrowed["due_date"],
                                "%Y-%m-%d"
                            ).date()

                            fine = 0

                            if today > due_date:

                                late_days = (today - due_date).days

                                fine = late_days * 10

                            current_user["balance"] -= fine

                            current_user["borrow_book"].remove(borrowed)

                            book["book_quantity"] += 1

                            Library.save_books()
                            Library.save_users()

                            return f"""
Book Returned Successfully

Fine: {fine}
"""

            return "Book Not Found"

        except Exception as e:
            return f"Error: {e}"


# =========================================
# GUI
# =========================================

lib = Library()

root = tk.Tk()

root.title("Library Management System")

root.geometry("800x650")

root.config(bg="#f5f5f5")


# =========================================
# CLEAR SCREEN
# =========================================

def clear_screen():

    for widget in root.winfo_children():
        widget.destroy()


# =========================================
# HOME PAGE
# =========================================

def home_page():

    clear_screen()

    tk.Label(
        root,
        text="Library Management System",
        font=("Arial", 26, "bold"),
        bg="#f5f5f5"
    ).pack(pady=40)

    tk.Button(
        root,
        text="Create Account",
        width=30,
        height=2,
        command=register_page
    ).pack(pady=10)

    tk.Button(
        root,
        text="Student Login",
        width=30,
        height=2,
        command=login_page
    ).pack(pady=10)

    tk.Button(
        root,
        text="Admin Login",
        width=30,
        height=2,
        command=admin_login_page
    ).pack(pady=10)


# =========================================
# REGISTER PAGE
# =========================================

def register_page():

    clear_screen()

    tk.Label(
        root,
        text="Create Account",
        font=("Arial", 22)
    ).pack(pady=20)

    fields = ["Name", "Age", "Email", "Password"]

    entries = {}

    for field in fields:

        tk.Label(root, text=field).pack()

        entry = tk.Entry(
            root,
            width=40,
            show="*" if field == "Password" else ""
        )

        entry.pack(pady=5)

        entries[field] = entry

    def register():

        result = lib.create_account(

            entries["Name"].get(),
            entries["Age"].get(),
            entries["Email"].get(),
            entries["Password"].get()

        )

        messagebox.showinfo("Result", result)

    tk.Button(
        root,
        text="Register",
        width=20,
        command=register
    ).pack(pady=20)

    tk.Button(
        root,
        text="Back",
        command=home_page
    ).pack()


# =========================================
# LOGIN PAGE
# =========================================

def login_page():

    clear_screen()

    tk.Label(
        root,
        text="Student Login",
        font=("Arial", 22)
    ).pack(pady=20)

    tk.Label(root, text="Account Number").pack()

    account_entry = tk.Entry(root, width=40)
    account_entry.pack(pady=5)

    tk.Label(root, text="Password").pack()

    password_entry = tk.Entry(root, width=40, show="*")
    password_entry.pack(pady=5)

    def login():

        user = lib.login(
            account_entry.get(),
            password_entry.get()
        )

        if user:
            student_dashboard(user)
        else:
            messagebox.showerror(
                "Error",
                "Invalid Credentials"
            )

    tk.Button(
        root,
        text="Login",
        width=20,
        command=login
    ).pack(pady=20)

    tk.Button(
        root,
        text="Back",
        command=home_page
    ).pack()


# =========================================
# STUDENT DASHBOARD
# =========================================

def student_dashboard(current_user):

    clear_screen()

    tk.Label(
        root,
        text=f"Welcome {current_user['name']}",
        font=("Arial", 22, "bold"),
        bg="#f5f5f5"
    ).pack(pady=20)

    # -------------------------------------
    # VIEW BOOKS
    # -------------------------------------
    def view_books():

        top = tk.Toplevel(root)

        top.title("Books")

        tree = ttk.Treeview(

            top,

            columns=(
                "ID",
                "Name",
                "Author",
                "Price",
                "Quantity"
            ),

            show="headings"
        )

        for col in (
            "ID",
            "Name",
            "Author",
            "Price",
            "Quantity"
        ):

            tree.heading(col, text=col)

        for book in Library.books:

            tree.insert(

                "",

                tk.END,

                values=(
                    book["book_id"],
                    book["book_name"],
                    book["book_author"],
                    book["book_price"],
                    book["book_quantity"]
                )
            )

        tree.pack(fill="both", expand=True)

    # -------------------------------------
    # BORROW BOOK
    # -------------------------------------
    def borrow_window():

        top = tk.Toplevel(root)

        tk.Label(top, text="Book ID").pack()

        id_entry = tk.Entry(top)
        id_entry.pack()

        tk.Label(top, text="Days").pack()

        days_entry = tk.Entry(top)
        days_entry.pack()

        def borrow():

            result = lib.borrow_book(

                current_user,

                id_entry.get(),

                days_entry.get()
            )

            messagebox.showinfo("Result", result)

        tk.Button(
            top,
            text="Borrow",
            command=borrow
        ).pack(pady=10)

    # -------------------------------------
    # RETURN BOOK
    # -------------------------------------
    def return_window():

        top = tk.Toplevel(root)

        tk.Label(top, text="Book ID").pack()

        id_entry = tk.Entry(top)
        id_entry.pack()

        def return_book():

            result = lib.return_book(
                current_user,
                id_entry.get()
            )

            messagebox.showinfo("Result", result)

        tk.Button(
            top,
            text="Return Book",
            command=return_book
        ).pack(pady=10)

    # -------------------------------------
    # DEPOSIT
    # -------------------------------------
    def deposit_window():

        top = tk.Toplevel(root)

        tk.Label(top, text="Amount").pack()

        amount_entry = tk.Entry(top)
        amount_entry.pack()

        def deposit():

            result = lib.deposit(
                current_user,
                amount_entry.get()
            )

            messagebox.showinfo("Result", result)

        tk.Button(
            top,
            text="Deposit",
            command=deposit
        ).pack(pady=10)

    # -------------------------------------
    # VIEW DETAILS
    # -------------------------------------
    def view_details():

        info = f"""
Name: {current_user['name']}
Email: {current_user['email']}
Balance: {current_user['balance']}
Borrowed Books: {len(current_user['borrow_book'])}
"""

        messagebox.showinfo("Account Details", info)

    # Buttons
    tk.Button(
        root,
        text="View Books",
        width=30,
        command=view_books
    ).pack(pady=5)

    tk.Button(
        root,
        text="Borrow Book",
        width=30,
        command=borrow_window
    ).pack(pady=5)

    tk.Button(
        root,
        text="Return Book",
        width=30,
        command=return_window
    ).pack(pady=5)

    tk.Button(
        root,
        text="Deposit Money",
        width=30,
        command=deposit_window
    ).pack(pady=5)

    tk.Button(
        root,
        text="View Account Details",
        width=30,
        command=view_details
    ).pack(pady=5)

    tk.Button(
        root,
        text="Logout",
        width=30,
        command=home_page
    ).pack(pady=20)


# =========================================
# ADMIN LOGIN
# =========================================

def admin_login_page():

    clear_screen()

    tk.Label(
        root,
        text="Admin Login",
        font=("Arial", 22)
    ).pack(pady=20)

    tk.Label(root, text="Email").pack()

    email_entry = tk.Entry(root, width=40)
    email_entry.pack(pady=5)

    tk.Label(root, text="Password").pack()

    password_entry = tk.Entry(root, width=40, show="*")
    password_entry.pack(pady=5)

    def login():

        if (

            email_entry.get() == "admin@gmail.com"
            and password_entry.get() == "1234"

        ):

            admin_dashboard()

        else:

            messagebox.showerror(
                "Error",
                "Invalid Admin Credentials"
            )

    tk.Button(
        root,
        text="Login",
        width=20,
        command=login
    ).pack(pady=20)

    tk.Button(
        root,
        text="Back",
        command=home_page
    ).pack()


# =========================================
# ADMIN DASHBOARD
# =========================================

def admin_dashboard():

    clear_screen()

    tk.Label(
        root,
        text="Admin Dashboard",
        font=("Arial", 24, "bold"),
        bg="#f5f5f5"
    ).pack(pady=20)

    # -------------------------------------
    # ADD BOOK
    # -------------------------------------
    def add_book_window():

        top = tk.Toplevel(root)

        fields = [
            "Book ID",
            "Book Name",
            "Author",
            "Price",
            "Quantity"
        ]

        entries = {}

        for field in fields:

            tk.Label(top, text=field).pack()

            entry = tk.Entry(top)
            entry.pack()

            entries[field] = entry

        def add():

            result = lib.add_book(

                entries["Book ID"].get(),
                entries["Book Name"].get(),
                entries["Author"].get(),
                entries["Price"].get(),
                entries["Quantity"].get()

            )

            messagebox.showinfo("Result", result)

        tk.Button(
            top,
            text="Add Book",
            command=add
        ).pack(pady=10)

    # -------------------------------------
    # VIEW BOOKS
    # -------------------------------------
    def view_books():

        top = tk.Toplevel(root)

        tree = ttk.Treeview(

            top,

            columns=(
                "ID",
                "Name",
                "Author",
                "Price",
                "Quantity"
            ),

            show="headings"
        )

        for col in (
            "ID",
            "Name",
            "Author",
            "Price",
            "Quantity"
        ):

            tree.heading(col, text=col)

        for book in Library.books:

            tree.insert(

                "",

                tk.END,

                values=(
                    book["book_id"],
                    book["book_name"],
                    book["book_author"],
                    book["book_price"],
                    book["book_quantity"]
                )
            )

        tree.pack(fill="both", expand=True)

    # -------------------------------------
    # REMOVE BOOK
    # -------------------------------------
    def remove_book_window():

        top = tk.Toplevel(root)

        tk.Label(top, text="Book ID").pack()

        id_entry = tk.Entry(top)
        id_entry.pack()

        def remove():

            result = lib.remove_book(id_entry.get())

            messagebox.showinfo("Result", result)

        tk.Button(
            top,
            text="Remove Book",
            command=remove
        ).pack(pady=10)

    # -------------------------------------
    # UPDATE BOOK
    # -------------------------------------
    def update_book_window():

        top = tk.Toplevel(root)

        fields = [
            "Book ID",
            "New Name",
            "New Author",
            "New Price",
            "New Quantity"
        ]

        entries = {}

        for field in fields:

            tk.Label(top, text=field).pack()

            entry = tk.Entry(top)
            entry.pack()

            entries[field] = entry

        def update():

            result = lib.update_book(

                entries["Book ID"].get(),
                entries["New Name"].get(),
                entries["New Author"].get(),
                entries["New Price"].get(),
                entries["New Quantity"].get()

            )

            messagebox.showinfo("Result", result)

        tk.Button(
            top,
            text="Update Book",
            command=update
        ).pack(pady=10)

    # -------------------------------------
    # VIEW USERS
    # -------------------------------------
    def view_users():

        top = tk.Toplevel(root)

        tree = ttk.Treeview(

            top,

            columns=(
                "Name",
                "Email",
                "Balance"
            ),

            show="headings"
        )

        tree.heading("Name", text="Name")
        tree.heading("Email", text="Email")
        tree.heading("Balance", text="Balance")

        for user in Library.users:

            tree.insert(

                "",

                tk.END,

                values=(
                    user["name"],
                    user["email"],
                    user["balance"]
                )
            )

        tree.pack(fill="both", expand=True)

    # -------------------------------------
    # REMOVE USER
    # -------------------------------------
    def remove_user_window():

        top = tk.Toplevel(root)

        tk.Label(top, text="User Email").pack()

        email_entry = tk.Entry(top)
        email_entry.pack()

        def remove():

            result = lib.remove_user(email_entry.get())

            messagebox.showinfo("Result", result)

        tk.Button(
            top,
            text="Remove User",
            command=remove
        ).pack(pady=10)

    # Buttons
    tk.Button(
        root,
        text="Add Book",
        width=30,
        command=add_book_window
    ).pack(pady=5)

    tk.Button(
        root,
        text="View Books",
        width=30,
        command=view_books
    ).pack(pady=5)

    tk.Button(
        root,
        text="Remove Book",
        width=30,
        command=remove_book_window
    ).pack(pady=5)

    tk.Button(
        root,
        text="Update Book",
        width=30,
        command=update_book_window
    ).pack(pady=5)

    tk.Button(
        root,
        text="View Users",
        width=30,
        command=view_users
    ).pack(pady=5)

    tk.Button(
        root,
        text="Remove User",
        width=30,
        command=remove_user_window
    ).pack(pady=5)

    tk.Button(
        root,
        text="Logout",
        width=30,
        command=home_page
    ).pack(pady=20)


# =========================================
# START APPLICATION
# =========================================

home_page()

root.mainloop()