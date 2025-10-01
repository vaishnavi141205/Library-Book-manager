# Library Management System

## Database Setup Instructions

### Prerequisites
- MySQL Server installed and running
- Python with PyMySQL package installed

### Setting Up the Database

1. **Import the Database Schema**
   - Open MySQL Workbench or your preferred MySQL client
   - Connect to your MySQL server
   - Execute the SQL script in the `library_database.sql` file

   Alternatively, you can run the following command in your terminal:
   ```
   mysql -u root -p < library_database.sql
   ```

2. **Configure Database Connection**
   - The application is configured to connect to the database with the following parameters:
     - Host: localhost
     - User: library_user
     - Password: library_password
     - Database: library_management
   
   - If you need to use different credentials, update the `setup_database()` function in `main.py`

### Database Structure

1. **Books Table**
   - Stores information about all books in the library
   - Fields: bid (Book ID), title, author, status

2. **Books_Issued Table**
   - Tracks currently issued books
   - Fields: issue_id, bid, issuedto, issued_date

3. **Store_Value Table**
   - Maintains complete history of all book transactions
   - Fields: transaction_id, bid, issuedto, issued_date, return_date

### Running the Application

1. Make sure your MySQL server is running
2. Run the application with:
   ```
   python main.py
   ```

### Troubleshooting

If you encounter database connection issues:

1. Verify MySQL server is running
2. Check that the database and user exist with correct privileges
3. Ensure the connection parameters in `main.py` match your MySQL configuration