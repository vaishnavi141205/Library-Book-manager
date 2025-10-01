import pymysql
from tkinter import messagebox, Tk

def test_database_connection():
    # Hide the main Tkinter window that's required for messagebox
    root = Tk()
    root.withdraw()
    
    try:
        # Connect to the database
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='Chaitu@2324',
            database='versewell',
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # Test query to verify connection
        cursor.execute("SELECT COUNT(*) FROM books")
        result = cursor.fetchone()
        
        messagebox.showinfo("Connection Successful", f"Successfully connected to the database!\nFound {result[0]} books in the database.")
        print(f"Connection successful! Found {result[0]} books in the database.")
        
    except pymysql.MySQLError as e:
        messagebox.showerror("Database Error", f"Error connecting to database: {e}")
        print(f"Error connecting to database: {e}")
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {e}")
        print(f"An unexpected error occurred: {e}")
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()
        root.destroy()

if __name__ == "__main__":
    test_database_connection()