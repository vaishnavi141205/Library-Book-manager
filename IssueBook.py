from tkinter import *
from PIL import ImageTk, Image
from tkinter import messagebox
import pymysql
from datetime import datetime
from tkmacosx import Button # Use tkmacosx Button

# Enter Table Names here
issueTable = "books_issued" # Old table, now unused
bookTable = "books"
store = "store_value" # Transaction history table

# --- Issue Logic (Unchanged) ---

def issue_book(con, cur, root, inf1, inf2):
    """Handles the book issue process."""
    bid = inf1.get().strip()
    issueto = inf2.get().strip()

    if not bid or not issueto:
        messagebox.showerror("Error", "All fields are required!")
        return

    # 1. Check if the book exists and is available
    checkAvailSql = f"SELECT status FROM {bookTable} WHERE bid = %s"
    try:
        cur.execute(checkAvailSql, (bid,))
        book_status = cur.fetchone()

        if book_status is None:
            messagebox.showerror("Error", "Book ID not present in the library.")
            return
        
        if book_status[0] == 'issued':
            messagebox.showerror("Error", "Book is already issued to another user.")
            return

    except Exception as e:
        messagebox.showerror("Error", f"Can't fetch data from Database. Error: {e}")
        return

    # 2. Proceed with issuing the book (update store_value and books table)
    issue_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Insert a new record into the transaction history table
    storeSql = f"INSERT INTO {store} (bid, issuedto, issued_date) VALUES (%s, %s, %s)"
    
    # Update the status in the main book table
    updateStatus = f"UPDATE {bookTable} SET status = 'issued' WHERE bid = %s"

    try:
        cur.execute(storeSql, (bid, issueto, issue_date))
        cur.execute(updateStatus, (bid,))
        con.commit()
        messagebox.showinfo("Success", "Book Issued Successfully!")
        
        inf1.delete(0, END)
        inf2.delete(0, END)
    except Exception as e:
        con.rollback()
        messagebox.showerror("Error", f"Transaction failed. Error: {e}")


# --- UI Setup (Updated for new design) ---

def issue(con, cur):
    """Creates the Issue Book window."""
    root = Toplevel() # Use Toplevel for a secondary window
    root.title("Issue Book")
    root.minsize(width=400, height=400)
    root.geometry("600x400")
    root.configure(bg="#F0F4F7") # Soft background

    # Heading Frame (Top Banner)
    headingFrame1 = Frame(root, bg="#2C3E50", bd=5)
    headingFrame1.place(relx=0.1, rely=0.1, relwidth=0.8, relheight=0.15)

    headingLabel = Label(headingFrame1, text="Issue a Book to Student", bg='#2C3E50', fg='white', font=('Montserrat', 18, 'bold'))
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Form Frame (White background for contrast)
    labelFrame = Frame(root, bg='white', bd=2, relief='solid', padx=10, pady=10)
    labelFrame.place(relx=0.1, rely=0.3, relwidth=0.8, relheight=0.45)

    # Professional font and color for labels
    label_style = {'bg': 'white', 'fg': '#34495E', 'font': ('Helvetica', 12, 'bold')}
    entry_style = {'bd': 1, 'relief': 'solid', 'font': ('Helvetica', 11)}

    # Book ID
    lb1 = Label(labelFrame, text="Book ID:", **label_style)
    lb1.place(relx=0.05, rely=0.15)
    inf1 = Entry(labelFrame, **entry_style)
    inf1.place(relx=0.35, rely=0.15, relwidth=0.6, relheight=0.15)

    # Issued To (Student/User Name)
    lb2 = Label(labelFrame, text="Issued To:", **label_style)
    lb2.place(relx=0.05, rely=0.4)
    inf2 = Entry(labelFrame, **entry_style)
    inf2.place(relx=0.35, rely=0.4, relwidth=0.6, relheight=0.15)
    
    # Submit Button - Primary action color (Green)
    IssueBtn = Button(labelFrame, text="ISSUE BOOK", bg='#299E87', fg='white', font=('Helvetica', 12, 'bold'),
                       command=lambda: issue_book(con, cur, root, inf1, inf2),
                       relief='flat', activebackground='#16A085')
    IssueBtn.place(relx=0.3, rely=0.7, relwidth=0.4, relheight=0.15)
    
    # Quit Button
    quitBtn = Button(root, text="Close", bg='#2C3E50', fg='white', font=('Helvetica', 12, 'bold'), 
                     command=root.destroy, relief='flat', activebackground='#34495E')
    quitBtn.place(relx=0.4, rely=0.8, relwidth=0.2, relheight=0.08)

    root.mainloop()
