# User Register and Login

from database import get_connection

# New User Register Pannum
def register_user(username, email, password, role):

    connection = get_connection()

    cursor = connection.cursor()

    # Username Already Irukka Check Pannum
    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()

    if user:
        connection.close()
        return False, "Username already exists"

    # New User Save Pannum
    cursor.execute(
        "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
        (username, email, password, role)
    )

    connection.commit()

    connection.close()

    return True, "Register success! Login pannu"

# User Login Check Pannum
def login_user(username, password, role):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username = ? AND password = ? AND role = ?",
        (username, password, role)
    )

    user = cursor.fetchone()

    connection.close()

    if user:
        return True
    else:
        return False
