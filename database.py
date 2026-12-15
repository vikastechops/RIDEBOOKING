import mysql.connector
from mysql.connector import Error

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="<<<password>",
            database="ride_booking_db",
            port=3306
        )
        if connection.is_connected():
            print("Connected to MySQL database")
            return connection
    except Error as erroroccured:
        print(f"Error connecting to MySQL: {erroroccured}")
        return None
db = get_db_connection()

if db:
    print("Database connection successful!")
    db.close()
