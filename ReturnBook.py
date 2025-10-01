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

# --- Return Logic (Unchanged) ---

def returnn(con, cur, root, bookInfo1, admin_username):
    """Handles the book return process and records the admin who processed the return."""
    bid = bookInfo1.get().strip()
    
    if not bid:
        messagebox.showerror('Error', "Book ID is required!")
        return

    try:
        # Step 1: Find the latest active loan for this book (where return_date is NULL).
        select_loan_sql = f"""
            SELECT issuedto 
            FROM {store} 
            WHERE bid = %s AND return_date IS NULL 
            ORDER BY issued_date DESC LIMIT 1
        """
        cur.execute(select_loan_sql, (bid,))
        latest_loan = cur.fetchone()
        
        if latest_loan is None:
            messagebox.showerror("Error", "Book ID not present in the active issued list (or already returned).")
            return

        # Get the current date and time
        return_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Step 2: Update the book status to 'available' in the main book table.
        update_book_status = f"UPDATE {bookTable} SET status = 'available' WHERE bid = %s AND status = 'issued'"
        cur.execute(update_book_status, (bid,))

        # Step 3: Update the transaction history with return details.
        # It updates the latest unreturned loan record.
        update_store_sql = f"""
            UPDATE {store} 
            SET return_date = %s, returned_by = %s
            WHERE bid = %s AND return_date IS NULL 
            ORDER BY issued_date DESC LIMIT 1
        """
        cur.execute(update_store_sql, (return_date, admin_username, bid))
        
        con.commit()
        messagebox.showinfo('Success', f"Book ID: {bid} returned successfully!")
        bookInfo1.delete(0, END)

    except Exception as e:
        con.rollback()
        messagebox.showerror("Error", f"Failed to process return. Error: {e}")

# --- UI Setup (Updated for new design) ---
        
def returnBook(con, cur, admin_username):
    """Creates the Return Book window."""
    root = Toplevel() # Use Toplevel for a secondary window
    root.title("Return Book")
    root.minsize(width=400, height=400)
    root.geometry("600x400")
    root.configure(bg="#F0F4F7") # Soft background

    # Heading Frame (Top Banner)
    headingFrame1 = Frame(root, bg="#2C3E50", bd=5)
    headingFrame1.place(relx=0.1, rely=0.1, relwidth=0.8, relheight=0.15)

    headingLabel = Label(headingFrame1, text="Process Book Return", bg='#2C3E50', fg='white', font=('Montserrat', 18, 'bold'))
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Form Frame (White background for contrast)
    labelFrame = Frame(root, bg='white', bd=2, relief='solid', padx=10, pady=10)
    labelFrame.place(relx=0.1, rely=0.3, relwidth=0.8, relheight=0.4)
        
    # Professional font and color for labels
    label_style = {'bg': 'white', 'fg': '#34495E', 'font': ('Helvetica', 12, 'bold')}
    entry_style = {'bd': 1, 'relief': 'solid', 'font': ('Helvetica', 11)}

    # Book ID to Return
    lb1 = Label(labelFrame, text="Enter Book ID to Return:", **label_style)
    lb1.place(relx=0.05, rely=0.2)
    bookInfo1 = Entry(labelFrame, **entry_style)
    bookInfo1.place(relx=0.05, rely=0.4, relwidth=0.9, relheight=0.15)

    # Return Button - Primary action color (Green)
    SubmitBtn = Button(labelFrame, text="RETURN BOOK", bg='#299E87', fg='white', font=('Helvetica', 12, 'bold'),
                       command=lambda: returnn(con, cur, root, bookInfo1, admin_username),
                       relief='flat', activebackground='#16A085')
    SubmitBtn.place(relx=0.3, rely=0.7, relwidth=0.4, relheight=0.15)
    
    # Quit Button
    quitBtn = Button(root, text="Close", bg='#2C3E50', fg='white', font=('Helvetica', 12, 'bold'), 
                     command=root.destroy, relief='flat', activebackground='#34495E')
    quitBtn.place(relx=0.4, rely=0.75, relwidth=0.2, relheight=0.08)

    root.mainloop()
