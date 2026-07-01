import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="plagiarism_db"
)

print("Connected successfully!")
