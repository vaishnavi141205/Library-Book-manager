from tkinter import *
from PIL import ImageTk, Image
from tkinter import messagebox
import pymysql
from tkmacosx import Button # Use tkmacosx Button

# Enter Table Names here
issueTable = "books_issued" # Table for issue history
bookTable = "books"  # Book Table
store = "store_value" # Table for transaction history

# --- Delete Logic (Mostly Unchanged) ---

def deleteBook(con, cur, root, bookInfo1):
    """Handles the deletion of a book record."""
    bid = bookInfo1.get().strip()
    
    if not bid:
        messagebox.showerror('Error', "Book ID is required!")
        return

    # SQL to delete from the main book table
    deleteSql = f"DELETE FROM {bookTable} WHERE bid = %s"
    # SQL to delete from the transaction history table
    deleteIssue = f"DELETE FROM {store} WHERE bid = %s"
    
    try:
        # Check if the book exists first
        cur.execute(f"SELECT * FROM {bookTable} WHERE bid = %s", (bid,))
        if cur.fetchone() is None:
            messagebox.showerror('Error', "Book ID not found in the database.")
            return

        # Perform deletion from the main book table
        cur.execute(deleteSql, (bid,))
        # Also perform deletion from the transaction history table (optional, but cleaner)
        cur.execute(deleteIssue, (bid,))
        con.commit()
        messagebox.showinfo('Success', f"Book ID: {bid} and all related transaction history Deleted Successfully")
    except Exception as e:
        messagebox.showerror("Error", f"Could not delete book. Please check Book ID. Error: {e}")

    bookInfo1.delete(0, END)

# --- UI Setup (Updated for new design) ---
    
def delete(con, cur):
    """Creates the Delete Book window."""
    root = Toplevel() # Use Toplevel for a secondary window
    root.title("Delete Book")
    root.minsize(width=400, height=400)
    root.geometry("600x400")
    root.configure(bg="#F0F4F7") # Soft background

    # Heading Frame (Top Banner)
    headingFrame1 = Frame(root, bg="#2C3E50", bd=5)
    headingFrame1.place(relx=0.1, rely=0.1, relwidth=0.8, relheight=0.15)

    headingLabel = Label(headingFrame1, text="Delete a Book Record", bg='#2C3E50', fg='white', font=('Montserrat', 18, 'bold'))
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Form Frame (White background for contrast)
    labelFrame = Frame(root, bg='white', bd=2, relief='solid', padx=10, pady=10)
    labelFrame.place(relx=0.1, rely=0.3, relwidth=0.8, relheight=0.4)

    # Professional font and color for labels
    label_style = {'bg': 'white', 'fg': '#34495E', 'font': ('Helvetica', 12, 'bold')}
    entry_style = {'bd': 1, 'relief': 'solid', 'font': ('Helvetica', 11)}
    
    # Book ID to Delete
    lb2 = Label(labelFrame, text="Enter Book ID to Delete:", **label_style)
    lb2.place(relx=0.05, rely=0.2)
    bookInfo1 = Entry(labelFrame, **entry_style)
    bookInfo1.place(relx=0.05, rely=0.4, relwidth=0.9, relheight=0.15)

    # Delete Button - Destructive action color (Red)
    SubmitBtn = Button(labelFrame, text="DELETE", bg='#E74C3C', fg='white', font=('Helvetica', 12, 'bold'),
                       command=lambda: deleteBook(con, cur, root, bookInfo1),
                       relief='flat', activebackground='#C0392B')
    SubmitBtn.place(relx=0.3, rely=0.7, relwidth=0.4, relheight=0.15)
    
    # Quit Button
    quitBtn = Button(root, text="Close", bg='#2C3E50', fg='white', font=('Helvetica', 12, 'bold'), 
                     command=root.destroy, relief='flat', activebackground='#34495E')
    quitBtn.place(relx=0.4, rely=0.75, relwidth=0.2, relheight=0.08)

    root.mainloop()
