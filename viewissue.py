from tkinter import *
from tkinter import messagebox
import pymysql
from datetime import datetime

# Define the table name
issueTable = "store_value"
bookTable = "books"

def ViewIssued(con, cur):
    root = Tk()
    root.title("View Issued Books")
    root.minsize(width=400, height=400)
    root.geometry()
    root.configure(bg="#F0F2F5")

    # Heading Frame
    headingFrame1 = Frame(root, bg="#34495E", bd=5)
    headingFrame1.place(relx=0.2, rely=0.05, relwidth=0.6, relheight=0.1)

    headingLabel = Label(headingFrame1, text="Issued Books List", bg='#34495E', fg='white', font=('Helvetica', 16, 'bold'))
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Frame for the list
    labelFrame = Frame(root, bg='white', bd=2, relief='solid')
    labelFrame.place(relx=0.05, rely=0.2, relwidth=0.9, relheight=0.6)

    # Create a canvas and a scrollbar
    canvas = Canvas(labelFrame, bg='white')
    canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
    
    scrollbar = Scrollbar(labelFrame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side=RIGHT, fill=Y)

    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.bind('<Configure>', lambda e: canvas.configure(scrollregion = canvas.bbox("all")))
    
    # Create an inner frame to hold the labels
    inner_frame = Frame(canvas, bg='white')
    canvas.create_window((0, 0), window=inner_frame, anchor="nw")

    # Table Headers
    header_font = ('Courier', 10, 'bold')
    Label(inner_frame, text="%-10s%-30s%-25s%-25s%-20s" % ('BID', 'Title', 'Issued To', 'Issue Date', 'Return Date'),
          bg='black', fg='white', font=header_font).pack(fill=X, padx=5, pady=5)
    
    Label(inner_frame, text="-"*120, bg='white', fg='#95A5A6').pack(fill=X, padx=5)
    
    # SQL query to get all issued books details, including book title
    # This query assumes the `return_date` column has been added to the `books_issued` table.
    get_issued_books_sql = f"SELECT bi.bid, b.title, bi.issuedto, bi.issued_date, bi.return_date FROM {issueTable} AS bi JOIN {bookTable} AS b ON bi.bid = b.bid"

    try:
        cur.execute(get_issued_books_sql)
        rows = cur.fetchall()

        if not rows:
            Label(inner_frame, text="No books are currently issued.", bg='white', fg='#34495E', font=('Helvetica', 11)).pack(pady=10)

        for i, row in enumerate(rows):
            bid = str(row[0])  # Book ID is a string
            title = row[1]
            issued_to = row[2]
            issue_date = row[3]
            return_date = row[4] if row[4] else "Not Returned"

            # Format the date objects to strings for better display
            if isinstance(issue_date, datetime):
                issue_date = issue_date.strftime("%Y-%m-%d %H:%M")
            if isinstance(return_date, datetime):
                return_date = return_date.strftime("%Y-%m-%d %H:%M")

            # Create a formatted label for each row
            data_font = ('Courier', 10)
            Label(inner_frame, text="%-10s%-30s%-25s%-25s%-20s" % (bid, title, issued_to, issue_date, return_date),
                  bg='white', fg='#34495E', font=data_font).pack(fill=X, padx=5, pady=2)
            if i < len(rows) - 1:
                Label(inner_frame, text="-"*120, bg='white', fg='#ECF0F1').pack(fill=X, padx=5)

    except Exception as e:
        messagebox.showerror("Error", f"Can't fetch data from Database. Error: {e}")

    # Exit button to close the window
    quitBtn = Button(root, text="CLOSE", bg='#FF6B6B', fg='white', font=('Helvetica', 12, 'bold'), command=root.destroy)
    quitBtn.place(relx=0.4, rely=0.9, relwidth=0.2, relheight=0.05)
    
    root.mainloop()