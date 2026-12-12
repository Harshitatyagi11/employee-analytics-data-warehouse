
from src.db_manager import DatabaseConnection

# Create two objects
db1 = DatabaseConnection()
db2 = DatabaseConnection()

# Check Singleton pattern
if db1 is db2:
    print("Singleton test passed.")
else:
    print("Singleton test failed.")

# Connect to MySQL
connection = db1.connect()

if connection:
    print("MySQL connection test passed.")
    db1.close()
else:
    print("MySQL connection test failed.")
