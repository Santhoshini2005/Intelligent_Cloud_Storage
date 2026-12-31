# Database Connection and Tables

import sqlite3

# Database Connect Pannum
def get_connection():

    connection = sqlite3.connect("storage.db")

    return connection

# Tables Create Pannum
def create_tables():

    connection = get_connection()

    cursor = connection.cursor()

    # Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT,
            password TEXT,
            role TEXT
        )
    """)

    # Files Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            filename TEXT,
            size REAL,
            tier TEXT,
            upload_date TEXT,
            last_access TEXT,
            access_count INTEGER
        )
    """)

    connection.commit()

    connection.close()
