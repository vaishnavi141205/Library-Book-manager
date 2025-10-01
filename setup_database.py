import pymysql
import os
import sys
from tkinter import messagebox, Tk

def setup_database():
    # Hide the main Tkinter window that's required for messagebox
    root = Tk()
    root.withdraw()
    
    try:
        # First, connect to MySQL server without specifying a database
        # NOTE: Update the password with your actual MySQL root password
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='Chaitu@2324',
            database='versewell',
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # Read the SQL file (Make sure 'library_database.sql' is in the same directory)
        with open('library_database.sql', 'r') as sql_file:
            sql_script = sql_file.read()
        
        # Split the SQL script into individual statements
        statements = sql_script.split(';')
        
        # Execute each statement
        for statement in statements:
            if statement.strip():
                # The first statement creates the database, subsequent statements use it
                cursor.execute(statement)
                connection.commit()
        
        messagebox.showinfo("Success", "Database setup completed successfully!")
        print("Database setup completed successfully!")
        
    except pymysql.MySQLError as e:
        messagebox.showerror("Database Error", f"Error setting up database. Please ensure MySQL is running and credentials are correct. Error: {e}")
        print(f"Error setting up database: {e}")
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {e}")
        print(f"An unexpected error occurred: {e}")
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()
        root.destroy()

if __name__ == "__main__":
    setup_database()
