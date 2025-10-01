from tkinter import *
from PIL import ImageTk, Image, ImageFilter
import pymysql
from tkinter import messagebox
import os
# Import all required module functions
from AddBook import addBook
from DeleteBook import delete
from ViewBooks import View
from IssueBook import issue
from ReturnBook import returnBook
from ViewHistory import ViewHistory # ViewHistory.py is the new name for viewissue.py

# ---

def main_screen(con, cur, current_admin_user):
    """
    Creates the main library admin dashboard with an enhanced, modern UI.
    """
    root = Tk()
    root.title("Library Management System - Admin: " + current_admin_user)
    root.geometry("900x650")
    # Soft, professional background color
    root.configure(bg="#C0C0C0") 

    # --- Background Image ---
    # Dynamic background with blur and transparency that resizes with window
    bg_label = None
    original_bg_img = None
    
    def resize_background(event=None):
        """Resize background image to match window size"""
        nonlocal bg_label, original_bg_img
        try:
            if original_bg_img is None:
                img_path = os.path.join(os.path.dirname(__file__), 'to.jpg')
                if os.path.exists(img_path):
                    # Load and apply blur to original image
                    original_bg_img = Image.open(img_path)
                    # Apply blur effect (reduced to 5 for subtle blur)
                    original_bg_img = original_bg_img.filter(ImageFilter.GaussianBlur(radius=5))
                else:
                    return
            
            # Get current window size
            width = root.winfo_width()
            height = root.winfo_height()
            
            # Resize image to current window size
            resized_img = original_bg_img.resize((width, height), Image.LANCZOS)
            # Convert to RGBA for transparency
            resized_img = resized_img.convert('RGBA')
            # Apply transparency (50%)
            alpha = 128
            resized_img.putalpha(alpha)
            bg_photo = ImageTk.PhotoImage(resized_img)
            
            if bg_label is None:
                bg_label = Label(root, image=bg_photo, bg="#C0C0C0")
                bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                bg_label.lower()
            else:
                bg_label.configure(image=bg_photo)
            
            bg_label.image = bg_photo  # Keep reference to prevent GC
        except Exception as e:
            pass
    
    # Bind resize event to update background
    root.bind('<Configure>', resize_background)
    # Initial background setup
    resize_background()

    # --- Header Frame (Top Banner) ---
    headingFrame1 = Frame(root, bg="#2C3E50", bd=5)  # A deep, professional blue-gray
    headingFrame1.place(relx=0.15, rely=0.05, relwidth=0.7, relheight=0.1)
    
    headingLabel = Label(headingFrame1, text="Library Management System", bg='#2C3E50', fg='#ECF0F1', font=('Montserrat', 22, 'bold'))
    headingLabel.place(relx=0, rely=0, relwidth=1, relheight=1)
    # --- Main Button Panel Frame ---
    # White background for button panel for high contrast and modern look
    button_frame = Frame(root, bg='white', bd=2, relief='flat', highlightbackground="#D3DCE0", highlightthickness=1)
    button_frame.place(relx=0.15, rely=0.2, relwidth=0.7, relheight=0.65)

    # Common style for buttons
    button_style = {
        'bg': "#152B42", # Green for primary actions
        'fg': 'white',
        'font': ('Montserrat', 14, 'bold'),
        'activebackground': "#1B2037",
        'activeforeground': 'white',
        'bd': 0,
        'relief': 'flat',
        'cursor': 'hand2'
    }
    
    # Buttons - Using tkmacosx.Button for consistent styling
    btn1 = Button(button_frame, text="1. Add New Book", command=lambda: addBook(con, cur, current_admin_user), **button_style)
    btn1.place(relx=0.05, rely=0.05, relwidth=0.9, relheight=0.13)

    btn2 = Button(button_frame, text="2. View issue History", command=lambda: ViewHistory(con, cur), **button_style)
    btn2.place(relx=0.05, rely=0.19, relwidth=0.9, relheight=0.13)

    btn3 = Button(button_frame, text="3. View All Books", command=lambda: View(con, cur), **button_style)
    btn3.place(relx=0.05, rely=0.33, relwidth=0.9, relheight=0.13)

    btn4 = Button(button_frame, text="4. Book issued to", command=lambda: issue(con, cur), **button_style)
    btn4.place(relx=0.05, rely=0.47, relwidth=0.9, relheight=0.13)

    btn5 = Button(button_frame, text="5. Return Book", command=lambda: returnBook(con, cur, current_admin_user), **button_style)
    btn5.place(relx=0.05, rely=0.61, relwidth=0.9, relheight=0.13)

    btn6 = Button(button_frame, text="6. Delete a Book", command=lambda: delete(con, cur), 
                  bg='#E74C3C', activebackground='#C0392B', **{k:v for k,v in button_style.items() if k not in ['bg', 'activebackground']}) # Red for delete
    btn6.place(relx=0.05, rely=0.75, relwidth=0.9, relheight=0.13)

    # Logout Button 
    quitBtn = Button(root, text="Logout/Close", bg='#E74C3C', fg='white', font=('Montserrat', 12, 'bold'), 
                     command=root.destroy, relief='flat', bd=0, cursor='hand2', activebackground='#C0392B')
    quitBtn.place(relx=0.4, rely=0.89, relwidth=0.2, relheight=0.06)

    root.mainloop()

if __name__ == "__main__":
    # Example connection (update with your DB credentials)
    con = pymysql.connect(host="localhost", user="root", password="", database="library")
    cur = con.cursor()
    current_admin_user = "admin"  # Replace with actual admin username if needed
    main_screen(con, cur, current_admin_user)
