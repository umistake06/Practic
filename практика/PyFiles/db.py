import sqlite3

def get_connection():

    return sqlite3.connect("DbFiles/database.db")

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT
        )
    ''')
    

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            mood INTEGER,
            productivity INTEGER,
            notes TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def add_user(user_id, username):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
        (user_id, username)
    )
    conn.commit()
    conn.close()

def add_record(user_id, date, mood, productivity, notes):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO records (user_id, date, mood, productivity, notes) VALUES (?, ?, ?, ?, ?)",
        (user_id, date, mood, productivity, notes)
    )
    conn.commit()
    conn.close()