from datetime import datetime
from database import get_connection

def save_file(username, filename, size):
    con = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    con.execute(
        "INSERT INTO files (username, filename, size, tier, upload_date, last_access, access_count) VALUES (?, ?, ?, 'Hot', ?, ?, 0)",
        (username, filename, size, now, now)
    )
    con.commit()
    con.close()

def get_files(username):
    con = get_connection()
    files = con.execute("SELECT * FROM files WHERE username=?", (username,)).fetchall()
    con.close()
    return files

def get_all_files():
    con = get_connection()
    files = con.execute("SELECT * FROM files").fetchall()
    con.close()
    return files

def delete_file(file_id):
    con = get_connection()
    con.execute("DELETE FROM files WHERE id=?", (file_id,))
    con.commit()
    con.close()

def update_access(file_id):
    con = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    con.execute(
        "UPDATE files SET last_access=?, access_count=access_count+1 WHERE id=?",
        (now, file_id)
    )
    con.commit()
    con.close()
def update_tier(file_id, tier):
    con = get_connection()
    con.execute("UPDATE files SET tier=? WHERE id=?", (tier, file_id))
    con.commit()
    con.close()