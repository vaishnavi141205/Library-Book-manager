from tkinter import *
from tkinter import messagebox
import pymysql
from datetime import datetime
# No tkmacosx Button needed

# Define the table name
issueTable = "books_issued" # Old table, unused
bookTable = "books" # Main book table
store = "store_value" # Transaction history table

# --- Global Style Variables ---
BG_COLOR = "#F0F4F7"          # Soft light background
HEADING_BG = "#2C3E50"        # Dark blue for header
HEADING_FG = "white"
HEADER_BG = "#ECF0F1"         # Light grey for table header
TEXT_FG = "#34495E"           # Dark text color
QUIT_BG = "#C0392B"           # Changed to Crimson Red for high visibility
ROW_MISSING_BG = '#FDEAEA'    # Light red background for unreturned items

HEAD_FONT = ('Montserrat', 18, 'bold')
HEADER_FONT = ('Courier', 11, 'bold')
DATA_FONT = ('Courier', 10)

# --- UI Setup ---

def ViewHistory(con, cur):
    """
    Displays the complete transaction history of issued and returned books.
    """
    root = Toplevel()
    root.title("View Transaction History")
    root.minsize(width=1000, height=600)
    root.geometry("1000x600")
    root.configure(bg=BG_COLOR)

    # Heading Frame (Top)
    headingFrame1 = Frame(root, bg=HEADING_BG, bd=5)
    headingFrame1.place(relx=0.1, rely=0.05, relwidth=0.8, relheight=0.1)

    headingLabel = Label(headingFrame1, text="Complete Book Transaction History", bg=HEADING_BG, fg=HEADING_FG, font=HEAD_FONT)
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Content Frame (Middle)
    labelFrame = Frame(root, bg='white', bd=2, relief='solid')
    labelFrame.place(relx=0.05, rely=0.2, relwidth=0.9, relheight=0.65)

    # Setup Scrollable Canvas
    canvas = Canvas(labelFrame, bg='white')
    canvas.pack(side=LEFT, fill=BOTH, expand=True)
    
    scrollbar = Scrollbar(labelFrame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side=RIGHT, fill=Y)
    canvas.configure(yscrollcommand=scrollbar.set)
    
    # Inner Frame to hold list content
    inner_frame = Frame(canvas, bg='white')
    # Set the inner frame width to ensure columns fit
    canvas.create_window((0, 0), window=inner_frame, anchor="nw", width=950) 
    
    def on_frame_configure(event):
        # Update scroll region size when content changes
        canvas.configure(scrollregion=canvas.bbox("all"))
    inner_frame.bind("<Configure>", on_frame_configure)
    
    # Bind mousewheel scrolling
    def on_mouse_wheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    canvas.bind_all("<MouseWheel>", on_mouse_wheel)

    # --- Header Row ---
    # Widths in CHARACTERS (ch): BID(8), TITLE(35), ISSUED TO(18), ISSUE DATE(25), RETURN DATE(22), RETURNED BY(15)
    
    header_frame = Frame(inner_frame, bg=HEADER_BG)
    header_frame.pack(fill=X, padx=5, pady=(5, 0))
    
    # Columns definition matching the data loop below (Using padx=(0, 5) for spacing)
    Label(header_frame, text="BID", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=8, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="TITLE", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=35, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="ISSUED TO", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=18, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="ISSUE DATE", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=25, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="RETURN DATE", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=22, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="RETURNED BY", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=15, anchor='w').pack(side=LEFT)
    
    # Separator line (Replaced character-based label with a proper Frame)
    SeparatorFrame = Frame(inner_frame, bg='#BDC3C7', height=1)
    SeparatorFrame.pack(fill=X, padx=5, pady=(2, 5))

    # SQL query for history.
    getHistory = f"""
        SELECT 
            s.bid, 
            b.title, 
            s.issuedto, 
            s.issued_date, 
            s.return_date,
            s.returned_by
        FROM {store} s
        JOIN {bookTable} b ON s.bid = b.bid
        ORDER BY s.issued_date DESC
    """
    
    try:
        cur.execute(getHistory)
        con.commit()
        rows = cur.fetchall()

        if not rows:
            Label(inner_frame, text="No transaction history found.", bg='white', fg=TEXT_FG, font=('Helvetica', 12)).pack(pady=20, padx=20)

        for row in rows:
            bid = str(row[0])
            title = row[1]
            issued_to = row[2]
            issue_date = row[3]
            return_date_obj = row[4]
            returned_by = row[5] if row[5] else "N/A"

            # Format the date objects to strings
            if isinstance(issue_date, datetime):
                issue_date_str = issue_date.strftime("%Y-%m-%d %H:%M")
            else:
                issue_date_str = str(issue_date) 

            if isinstance(return_date_obj, datetime):
                return_date_str = return_date_obj.strftime("%Y-%m-%d %H:%M")
                return_date_color = TEXT_FG
                row_bg = 'white'
            else:
                 return_date_str = "NOT RETURNED"
                 return_date_color = '#E74C3C' # Red color for missing return
                 row_bg = ROW_MISSING_BG # Light red background
            
            # Truncate strings for display consistency, matching header widths
            title_text = title[:34] + ('...' if len(title) > 34 else '')
            issued_to_text = issued_to[:17] + ('...' if len(issued_to) > 17 else '')
            returned_by_text = returned_by[:14] + ('...' if len(returned_by) > 14 else '')

            # Use Frame to hold the row for precise alignment
            row_frame = Frame(inner_frame, bg=row_bg)
            row_frame.pack(fill=X, padx=5, pady=1)

            # Columns defined with fixed width (ch) - MUST match header widths
            # BID (Width 8)
            Label(row_frame, text=bid, bg=row_bg, fg=TEXT_FG, font=DATA_FONT, width=8, anchor='w').pack(side=LEFT, padx=(0, 5))
            
            # TITLE (Width 35)
            Label(row_frame, text=title_text, bg=row_bg, fg=TEXT_FG, font=DATA_FONT, width=35, anchor='w').pack(side=LEFT, padx=(0, 5))
            
            # ISSUED TO (Width 18)
            Label(row_frame, text=issued_to_text, bg=row_bg, fg=TEXT_FG, font=DATA_FONT, width=18, anchor='w').pack(side=LEFT, padx=(0, 5))

            # ISSUE DATE (Width 25)
            Label(row_frame, text=issue_date_str, bg=row_bg, fg=TEXT_FG, font=DATA_FONT, width=25, anchor='w').pack(side=LEFT, padx=(0, 5))

            # RETURN DATE (Width 22) - Color coded
            Label(row_frame, text=return_date_str, bg=row_bg, fg=return_date_color, font=DATA_FONT, width=22, anchor='w').pack(side=LEFT, padx=(0, 5))

            # RETURNED BY (Width 15)
            Label(row_frame, text=returned_by_text, bg=row_bg, fg=TEXT_FG, font=DATA_FONT, width=15, anchor='w').pack(side=LEFT)


    except Exception as e:
        messagebox.showerror("Error", f"Can't fetch transaction history. Error: {e}")
        # Display an error placeholder in the inner frame
        Label(inner_frame, text="--- DATABASE ERROR ---", bg='#FBEFF0', fg='#E74C3C', font=('Helvetica', 12, 'bold')).pack(pady=20, padx=20)


    # Quit Button (Bottom) - Enhanced Style
    quitBtn = Button(root, text="Close", bg=QUIT_BG, fg='white', font=('Helvetica', 13, 'bold'), 
                     command=root.destroy, relief='raised', 
                     activebackground='#A93226', activeforeground='white', # Darker red on click
                     bd=3, cursor='hand2', pady=5) # Modern styling for better UX
    quitBtn.place(relx=0.4, rely=0.9, relwidth=0.2, relheight=0.08)

    root.mainloop()
