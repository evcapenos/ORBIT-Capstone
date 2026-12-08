import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        user="me",
        password= [password hidden for the sake of this being uploaded publicly sry],
        database="orbit_db"
    )