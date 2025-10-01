from tkinter import *
from PIL import ImageTk, Image
import pymysql
from tkinter import messagebox
import os
# Import main_screen from main.py and Button from tkmacosx for styling
from main import main_screen 
from tkmacosx import Button  

# Global variables for database connection
con = None
cur = None
current_admin_user = None 

# --- Database Setup and Login Logic (Unchanged) ---

def setup_database():
    """Establishes the database connection."""
    global con, cur
    try:
        # NOTE: Update the password with your actual MySQL root password
        con = pymysql.connect(
            host='localhost',
            user='root',
            password='Chaitu@2324',
            database='versewell'
        )
        cur = con.cursor()
        print("Successfully connected to the database.")
        return True
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not connect to the database. Please ensure MySQL is running and the 'versewell' database exists. Error: {e}")
        con = None
        cur = None
        return False

def check_login(login_root, username_entry, password_entry):
    """Checks credentials against the MySQL admin table."""
    global current_admin_user
    username = username_entry.get().strip()
    password = password_entry.get() 
    
    if not username or not password:
        messagebox.showerror("Login Failed", "Username and Password are required.")
        return

    sql = "SELECT username FROM admin WHERE username = %s AND password = %s"
    
    try:
        cur.execute(sql, (username, password))
        admin_record = cur.fetchone()
        
        if admin_record:
            current_admin_user = admin_record[0]
            login_root.destroy()
            # Pass connection and admin user to main screen
            main_screen(con, cur, current_admin_user) 
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            
    except Exception as e:
        messagebox.showerror("Database Error", f"Login failed due to a database error: {e}")

# --- UI Setup (Updated for new design) ---

def login_screen():
    """Creates the admin login window with a clean, modern design."""
    if not setup_database():
        return
        
    login_root = Tk()
    login_root.title("Library Admin Login")
    login_root.geometry("450x300")
    # Soft, professional background color
    login_root.configure(bg="#F0F4F7") 
    login_root.resizable(True, True)  # Allow window resizing
    
    # Maximize window on startup
    login_root.state('zoomed')  # For Windows/Linux
    # For macOS, use:
    # login_root.attributes('-zoomed', True)

    # Main Title Header
    header_frame = Frame(login_root, bg="#2C3E50", padx=10, pady=10)
    header_frame.pack(fill='x')
    Label(header_frame, text="Library Admin Access", font=('Helvetica', 18, 'bold'), 
          bg="#2C3E50", fg="white").pack(pady=5)

    # Form Frame (White background for contrast)
    form_frame = Frame(login_root, bg='white', padx=20, pady=20, bd=1, relief='solid')
    form_frame.pack(pady=20)
    
    label_style = {'bg': 'white', 'fg': '#34495E', 'font': ('Helvetica', 12, 'bold')}
    entry_style = {'font': ('Helvetica', 12), 'bd': 1, 'relief': 'solid', 'width': 20}

    # Username Input
    Label(form_frame, text="Username:", **label_style).grid(row=0, column=0, pady=10, padx=10, sticky='w')
    username_entry = Entry(form_frame, **entry_style)
    username_entry.grid(row=0, column=1, pady=10, padx=10)

    # Password Input
    Label(form_frame, text="Password:", **label_style).grid(row=1, column=0, pady=10, padx=10, sticky='w')
    password_entry = Entry(form_frame, **entry_style, show='*')
    password_entry.grid(row=1, column=1, pady=10, padx=10)

    # Login Button (using tkmacosx Button for consistent green color)
    login_btn = Button(login_root, text="LOGIN", bg='#299E87', fg='white', font=('Helvetica', 12, 'bold'),
                       command=lambda: check_login(login_root, username_entry, password_entry),
                       activebackground='#27AE60', relief='flat', bd=0, cursor='hand2',
                       width=150)
    login_btn.pack(pady=15)
    
    # Bind Enter key to login action
    login_root.bind('<Return>', lambda event: check_login(login_root, username_entry, password_entry))

    login_root.mainloop()

if __name__ == '__main__':
    login_screen()
