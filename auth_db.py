import mysql.connector
import bcrypt
import os
from dotenv import load_dotenv
import random
from datetime import datetime, timedelta
import smtplib
from email.message import EmailMessage

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
    "port": 3306
}

# ---------------- CONNECTION ----------------
def get_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as e:
        print("DB Connection Error:", e)
        return None


# ---------------- OTP SYSTEM ----------------
def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp_email(receiver, otp):
    sender = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")

    msg = EmailMessage()
    msg.set_content(f"Your OTP for password reset is: {otp}\n\nValid for 5 minutes.")
    msg["Subject"] = "Password Reset OTP"
    msg["From"] = sender
    msg["To"] = receiver

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)


def create_otp(username):
    conn = get_connection()
    if not conn:
        return False

    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT email FROM users WHERE username=%s", (username,))
    user = cursor.fetchone()

    if not user or not user["email"]:
        cursor.close()
        conn.close()
        return False

    otp = generate_otp()
    expiry = datetime.now() + timedelta(minutes=5)

    cursor.execute(
        "UPDATE users SET otp=%s, otp_expiry=%s WHERE username=%s",
        (otp, expiry, username)
    )
    conn.commit()

    cursor.close()
    conn.close()

    send_otp_email(user["email"], otp)
    return True


def verify_otp(username, otp_input):
    conn = get_connection()
    if not conn:
        return False

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT otp, otp_expiry FROM users WHERE username=%s",
        (username,)
    )
    data = cursor.fetchone()

    if not data or not data["otp"] or not data["otp_expiry"]:
        cursor.close()
        conn.close()
        return False

    if datetime.now() > data["otp_expiry"]:
        cursor.close()
        conn.close()
        return False

    if otp_input != data["otp"]:
        cursor.close()
        conn.close()
        return False

    # Clear OTP after successful verification
    cursor.execute(
        "UPDATE users SET otp=NULL, otp_expiry=NULL WHERE username=%s",
        (username,)
    )
    conn.commit()

    cursor.close()
    conn.close()
    return True


# ---------------- PASSWORD ----------------
def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())


# ---------------- USER EXISTS ----------------
def user_exists(username):
    conn = get_connection()
    if not conn:
        return False

    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE LOWER(username)=LOWER(%s)", (username,))
    exists = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    return exists


# ---------------- REGISTER ----------------
def register_user(username, password, email, role):
    username = username.strip()

    if user_exists(username):
        return False

    conn = get_connection()
    if not conn:
        return False

    cursor = conn.cursor()

    try:
        hashed = hash_password(password)
        cursor.execute("""
            INSERT INTO users (username, password, email, role, status)
            VALUES (%s, %s, %s, %s, 'active')
        """, (username, hashed, email, role))
        conn.commit()
        return True
    except Exception as e:
        print("Register error:", e)
        return False
    finally:
        cursor.close()
        conn.close()


# ---------------- LOGIN ----------------
def login_user(username, password):
    conn = get_connection()
    if not conn:
        return None

    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT id AS user_id, password, role, status
        FROM users
        WHERE LOWER(username)=LOWER(%s)
    """, (username,))

    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if not user or user["status"] != "active":
        return None

    if verify_password(password, user["password"]):
        return {"user_id": user["user_id"], "role": user["role"]}

    
    if user["status"] == "deleted":
        return None



# ---------------- RESET PASSWORD ----------------
def reset_password(username, new_password):
    conn = get_connection()
    if not conn:
        return False

    cursor = conn.cursor()

    new_hash = hash_password(new_password)

    cursor.execute(
        "UPDATE users SET password=%s WHERE username=%s",
        (new_hash, username)
    )
    conn.commit()

    cursor.close()
    conn.close()
    return True


# ---------------- HISTORY ----------------
def save_history(user_id, similarity, result):
    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO history (user_id, similarity, result) VALUES (%s, %s, %s)",
        (user_id, similarity, result)
    )
    conn.commit()
    cursor.close()
    conn.close()


def get_history(user_id):
    conn = get_connection()
    if not conn:
        return []

    cursor = conn.cursor()
    cursor.execute("""
        SELECT similarity, result, timestamp
        FROM history
        WHERE user_id=%s
        ORDER BY timestamp DESC
    """, (user_id,))
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data


def get_user_stats(user_id):
    conn = get_connection()
    if not conn:
        return (0, 0, 0)

    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*), AVG(similarity), MAX(similarity)
        FROM history WHERE user_id=%s
    """, (user_id,))
    stats = cursor.fetchone()
    cursor.close()
    conn.close()
    return stats


# ---------------- ADMIN ----------------
# ---------------- ADMIN ----------------
def get_all_users():
    conn = get_connection()
    if not conn:
        return []

    try:
        import pandas as pd

        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                id AS ID,
                username AS Username,
                role AS Role,
                status AS Status,
                IFNULL(created_at, NOW()) AS `Created At`
            FROM users
            ORDER BY created_at DESC
        """)

        users = cursor.fetchall()

        # ---- Convert safely to DataFrame ----
        if not users:
            return pd.DataFrame(columns=[
                "ID", "Username", "Role", "Status", "Created At"
            ])

        df = pd.DataFrame(users)

        # Prevent NaN showing in UI
        df.fillna("", inplace=True)

        return df

    except Exception as e:
        print("Admin fetch users error:", e)
        return []

    finally:
        cursor.close()
        conn.close()


def set_user_status(user_id, status):
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET status=%s WHERE id=%s",
            (status, user_id)
        )
        conn.commit()
        return True

    except Exception as e:
        print("Status update error:", e)
        return False

    finally:
        cursor.close()
        conn.close()


def update_user_role(user_id, role):
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET role=%s WHERE id=%s",
            (role, user_id)
        )
        conn.commit()
        return True

    except Exception as e:
        print("Role update error:", e)
        return False

    finally:
        cursor.close()
        conn.close()


def delete_user(user_id):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            UPDATE users
            SET status = %s
            WHERE user_id = %s
        """

        values = ("deleted", user_id)

        cursor.execute(query, values)
        conn.commit()

        return True

    except Exception as e:
        print("Delete User Error:", e)
        return False

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()



# ---------------- ADMIN HISTORY ----------------
def get_all_history():
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor()   # ✅ REMOVE dictionary=True

        cursor.execute("""
            SELECT 
                u.username,
                h.similarity,
                h.result,
                h.timestamp
            FROM history h
            JOIN users u ON h.user_id = u.id
            ORDER BY h.timestamp DESC
        """)

        data = cursor.fetchall()   # returns tuples
        return data

    except Exception as e:
        print("Admin history error:", e)
        return []

    finally:
        cursor.close()
        conn.close()
def restore_user(user_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "UPDATE users SET status=%s WHERE id=%s",
        ("active", user_id)
    )

    conn.commit()
    cur.close()
    conn.close()

