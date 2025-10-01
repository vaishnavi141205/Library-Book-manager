from tkinter import *
from PIL import ImageTk, Image
from tkinter import messagebox
import pymysql
# Removed unused library (tkmacosx)

# Enter Table Names here
bookTable = "books" 

# --- Global Style Variables ---
BG_COLOR = "#F0F4F7"          # Soft light background
HEADING_BG = "#2C3E50"        # Dark blue for header
HEADING_FG = "white"
HEADER_BG = "#ECF0F1"         # Light grey for table header
TEXT_FG = "#34495E"           # Dark text color
QUIT_BG = "#C0392B"           # Changed to Crimson Red for high visibility
ROW_BG = 'white' # Background color for all rows

HEAD_FONT = ('Montserrat', 18, 'bold')
HEADER_FONT = ('Courier', 11, 'bold')
DATA_FONT = ('Courier', 10)

# --- UI Setup ---

def View(con, cur): 
    """Displays all books in the library, including the admin who added them."""
    
    root = Toplevel()
    root.title("View All Books")
    root.minsize(width=900, height=600)
    root.geometry("900x600")
    root.configure(bg=BG_COLOR)

    # Heading Frame (Top)
    headingFrame1 = Frame(root, bg=HEADING_BG, bd=5)
    headingFrame1.place(relx=0.1, rely=0.05, relwidth=0.8, relheight=0.1)

    headingLabel = Label(headingFrame1, text="Complete Library Book Inventory", bg=HEADING_BG, fg=HEADING_FG, font=HEAD_FONT)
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
    canvas.create_window((0, 0), window=inner_frame, anchor="nw", width=850) 
    
    def on_frame_configure(event):
        # Update scroll region size when content changes
        canvas.configure(scrollregion=canvas.bbox("all"))
    inner_frame.bind("<Configure>", on_frame_configure)
    
    # Bind mousewheel scrolling
    def on_mouse_wheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    canvas.bind_all("<MouseWheel>", on_mouse_wheel)

    # --- Header Row ---
    # Widths in CHARACTERS (ch): BID(10), TITLE(35), AUTHOR(25), STATUS(15), ADDED BY(15)
    
    header_frame = Frame(inner_frame, bg=HEADER_BG)
    header_frame.pack(fill=X, padx=5, pady=(5, 0))
    
    # Columns definition matching the data loop below (Using padx=(0, 5) for spacing)
    Label(header_frame, text="BID", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=10, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="TITLE", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=35, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="AUTHOR", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=25, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="STATUS", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=15, anchor='w').pack(side=LEFT, padx=(0, 5))
    Label(header_frame, text="ADDED BY", bg=HEADER_BG, fg=TEXT_FG, font=HEADER_FONT, width=15, anchor='w').pack(side=LEFT)
    
    # Separator line
    SeparatorFrame = Frame(inner_frame, bg='#BDC3C7', height=1)
    SeparatorFrame.pack(fill=X, padx=5, pady=(2, 5))

    # SQL query now includes the 'added_by' column
    getBooks = f"SELECT bid, title, author, status, added_by FROM {bookTable}"
    
    try:
        cur.execute(getBooks)
        con.commit()
        books = cur.fetchall()
        
        if not books:
            Label(inner_frame, text="No books in the library.", bg='white', fg=TEXT_FG, font=('Helvetica', 12)).pack(pady=20, padx=20)

        for book in books:
            # Book structure: (bid, title, author, status, added_by)
            
            status_text = book[3].capitalize()
            # Color code status
            status_color = '#2ECC71' if status_text.lower() == 'available' else '#E74C3C' # Green vs Red
            
            # Truncate strings for display consistency
            title_text = book[1][:34] + ('...' if len(book[1]) > 34 else '')
            author_text = book[2][:24] + ('...' if len(book[2]) > 24 else '')
            added_by_text = book[4][:14] + ('...' if len(book[4]) > 14 else '')
            
            # Use Frame to hold the row for alignment
            row_frame = Frame(inner_frame, bg=ROW_BG)
            row_frame.pack(fill=X, padx=5, pady=1)

            # BID (Width 10)
            Label(row_frame, text=str(book[0]), bg=ROW_BG, fg=TEXT_FG, font=DATA_FONT, width=10, anchor='w').pack(side=LEFT, padx=(0, 5))
            
            # TITLE (Width 35)
            Label(row_frame, text=title_text, bg=ROW_BG, fg=TEXT_FG, font=DATA_FONT, width=35, anchor='w').pack(side=LEFT, padx=(0, 5))
            
            # AUTHOR (Width 25)
            Label(row_frame, text=author_text, bg=ROW_BG, fg=TEXT_FG, font=DATA_FONT, width=25, anchor='w').pack(side=LEFT, padx=(0, 70))
            
            # STATUS (Width 15) - separate label for coloring
            Label(row_frame, text=status_text, bg=ROW_BG, fg=status_color, font=DATA_FONT, width=15, anchor='w').pack(side=LEFT, padx=(0, 20))

            # ADDED BY (Width 15)
            Label(row_frame, text=added_by_text, bg=ROW_BG, fg=TEXT_FG, font=DATA_FONT, width=15, anchor='w').pack(side=LEFT)


    except Exception as e:
        messagebox.showerror("Error", f"Can't fetch book data. Error: {e}")
        # Display an error placeholder in the inner frame
        Label(inner_frame, text="--- DATABASE ERROR ---", bg='#FBEFF0', fg='#E74C3C', font=('Helvetica', 12, 'bold')).pack(pady=20, padx=20)


    # Quit Button (Bottom) - Enhanced Style
    quitBtn = Button(root, text="Close", bg=QUIT_BG, fg='white', font=('Helvetica', 13, 'bold'), 
                     command=root.destroy, relief='raised', 
                     activebackground='#A93226', activeforeground='white',
                     bd=3, cursor='hand2', pady=5) # Added bd, cursor, and pady for better appearance
    quitBtn.place(relx=0.4, rely=0.9, relwidth=0.2, relheight=0.08)

    root.mainloop()
