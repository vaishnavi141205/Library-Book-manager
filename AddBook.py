from tkinter import *
from tkinter import messagebox
from tkinter import ttk # Used for Combobox (Dropdown)
from tkinter.simpledialog import askstring
import pymysql
import secrets
import string
import requests
from tkmacosx import Button # Use tkmacosx Button

# MySQL Table names
bookTable = "books"
store = "store_value" # Used for issue/return history

# --- Utility Functions (Mostly Unchanged) ---

def generate_book_id(cur, length=6):
    """Generates a unique, random alphanumeric Book ID."""
    alphabet = string.ascii_lowercase + string.digits
    while True:
        bid = ''.join(secrets.choice(alphabet) for _ in range(length))
        cur.execute(f"SELECT bid FROM {bookTable} WHERE bid=%s", (bid,))
        if not cur.fetchone():
            return bid

def bookRegister(con, cur, root, bookInfo1, bookInfo2, bookInfo3, status_var, admin_username):
    """Handles the book registration process and saves the added_by admin."""
    bid = bookInfo1.get().strip()
    title = bookInfo2.get().strip()
    author = bookInfo3.get().strip()
    status = status_var.get().strip().lower()

    if not title or not author or not status:
        messagebox.showerror('Error', "Title, Author, and Status are required!")
        return

    if status not in ['available', 'issued']:
        messagebox.showerror('Error', "Status must be 'available' or 'issued'.")
        return

    # Generate Book ID if not provided
    if not bid:
        try:
            bid = generate_book_id(cur)
            bookInfo1.delete(0, END)
            bookInfo1.insert(0, bid)
        except Exception as e:
            messagebox.showerror('Error', f"Could not generate unique Book ID. Error: {e}")
            return
    
    # SQL to check for existing book ID
    checkSql = f"SELECT * FROM {bookTable} WHERE bid = %s"
    # SQL to insert a new book record, including the admin who added it
    insertBook = f"INSERT INTO {bookTable} (bid, title, author, status, added_by) VALUES (%s, %s, %s, %s, %s)"

    try:
        cur.execute(checkSql, (bid,))
        if cur.fetchone():
             messagebox.showerror('Error', f"Book ID {bid} already exists!")
             return

        cur.execute(insertBook, (bid, title, author, status, admin_username))
        con.commit()
        messagebox.showinfo('Success', "Book added successfully!")
        
        # Clear the form fields after successful submission
        bookInfo1.delete(0, END)
        bookInfo2.delete(0, END)
        bookInfo3.delete(0, END)
        status_var.set("available") # Reset dropdown
        
    except Exception as e:
        messagebox.showerror("Error", f"Failed to register book in database. Error: {e}")

# --- Google Books API Search (Unchanged) ---
        
def searchGoogleBooks(bookInfo2, bookInfo3):
    """Fetches book info from Google Books API and populates fields."""
    title_query = askstring("Google Books Search", "Enter a Book Title to search:")
    if not title_query:
        return

    try:
        # Example API call structure for searching by title
        api_url = f"https://www.googleapis.com/books/v1/volumes?q=intitle:{title_query}&maxResults=1"
        response = requests.get(api_url)
        data = response.json()

        if data.get('items'):
            volume_info = data['items'][0]['volumeInfo']
            
            # Extract Title
            title = volume_info.get('title', 'N/A')
            
            # Extract Author(s)
            authors = volume_info.get('authors', ['N/A'])
            author = ', '.join(authors) # Join list of authors into a single string
            
            # Populate the Tkinter fields
            bookInfo2.delete(0, END)
            bookInfo2.insert(0, title)
            bookInfo3.delete(0, END)
            bookInfo3.insert(0, author)
            
            messagebox.showinfo('Search Success', f"Found: '{title}' by {author}")
        else:
            messagebox.showinfo('Search Result', f"No results found for '{title_query}'.")

    except Exception as e:
        messagebox.showerror('Search Error', f"An error occurred during search: {e}")

# --- UI Setup (Updated for new design) ---
        
def addBook(con, cur, admin_username):
    """Creates the Add Book window."""
    root = Toplevel() # Use Toplevel for a secondary window
    root.title("Add Book")
    root.minsize(width=400, height=500)
    root.geometry("600x450")
    root.configure(bg="#F0F4F7") # Soft background

    # Heading Frame (Top Banner)
    headingFrame1 = Frame(root, bg="#2C3E50", bd=5)
    headingFrame1.place(relx=0.1, rely=0.05, relwidth=0.8, relheight=0.12)

    headingLabel = Label(headingFrame1, text="Add New Book Details", bg='#2C3E50', fg='white', font=('Montserrat', 18, 'bold'))
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Form Frame (White background for contrast)
    labelFrame = Frame(root, bg='white', bd=2, relief='solid', padx=10, pady=10)
    labelFrame.place(relx=0.1, rely=0.22, relwidth=0.8, relheight=0.6)

    # Professional font and color for labels
    label_style = {'bg': 'white', 'fg': '#34495E', 'font': ('Helvetica', 12, 'bold')}
    entry_style = {'bd': 1, 'relief': 'solid', 'font': ('Helvetica', 11)}

    # Book ID (Optional, will be generated if left empty)
    lb1 = Label(labelFrame, text="Book ID (Auto-Gen if empty):", **label_style)
    lb1.place(relx=0.05, rely=0.1)
    bookInfo1 = Entry(labelFrame, **entry_style)
    bookInfo1.place(relx=0.35, rely=0.1, relwidth=0.6, relheight=0.1)

    # Title
    lb2 = Label(labelFrame, text="Title:", **label_style)
    lb2.place(relx=0.05, rely=0.25)
    bookInfo2 = Entry(labelFrame, **entry_style)
    bookInfo2.place(relx=0.35, rely=0.25, relwidth=0.6, relheight=0.1)
    
    # Author
    lb3 = Label(labelFrame, text="Author:", **label_style)
    lb3.place(relx=0.05, rely=0.4)
    bookInfo3 = Entry(labelFrame, **entry_style)
    bookInfo3.place(relx=0.35, rely=0.4, relwidth=0.6, relheight=0.1)
    
    # Status Dropdown (using ttk for better look)
    lb4 = Label(labelFrame, text="Status:", **label_style)
    lb4.place(relx=0.05, rely=0.55)
    
    status_var = StringVar(root)
    status_var.set("available") # default value
    status_options = ["available", "issued"]
    # Using ttk.Combobox for a native-looking dropdown
    status_menu = ttk.Combobox(labelFrame, textvariable=status_var, values=status_options, font=('Helvetica', 11), state='readonly')
    status_menu.place(relx=0.35, rely=0.55, relwidth=0.6, relheight=0.1)

    # --- Buttons (Using tkmacosx Button) ---
    
    # Submit Button - Primary action color (Green)
    SubmitBtn = Button(labelFrame, text="ADD BOOK", bg='#299E87', fg='white', font=('Helvetica', 12, 'bold'),
                       command=lambda: bookRegister(con, cur, root, bookInfo1, bookInfo2, bookInfo3, status_var, admin_username),
                       relief='flat', activebackground='#16A085')
    SubmitBtn.place(relx=0.55, rely=0.75, relwidth=0.4, relheight=0.15)
    
    # Google Books Search Button - Secondary action color (Deep Blue-Gray)
    SearchBtn = Button(labelFrame, text="Search Online", bg='#2C3E50', fg='white', font=('Helvetica', 12, 'bold'),
                       command=lambda: searchGoogleBooks(bookInfo2, bookInfo3),
                       relief='flat', activebackground='#34495E')
    SearchBtn.place(relx=0.05, rely=0.75, relwidth=0.4, relheight=0.15)
    
    # Quit Button
    quitBtn = Button(root, text="Close", bg='#E74C3C', fg='white', font=('Helvetica', 12, 'bold'), 
                     command=root.destroy, relief='flat', activebackground='#C0392B')
    quitBtn.place(relx=0.4, rely=0.88, relwidth=0.2, relheight=0.08)

    root.mainloop()
