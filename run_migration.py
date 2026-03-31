import mysql.connector

sql_statements = [
    "ALTER TABLE tickets ADD COLUMN gender ENUM('M', 'F') NULL;",
    "ALTER TABLE tickets ADD COLUMN age INT NULL;",
    "ALTER TABLE tickets ADD COLUMN amount DECIMAL(10,2) NULL;",
    "ALTER TABLE tickets ADD COLUMN locked_at TIMESTAMP NULL;",
    "ALTER TABLE tickets MODIFY COLUMN status ENUM('Locked', 'Booked', 'Cancelled', 'Completed') DEFAULT 'Locked';"
]

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Raghav#7612",
        database="DBMS"
    )
    cursor = conn.cursor()
    for sql in sql_statements:
        try:
            print(f"Executing: {sql}")
            cursor.execute(sql)
        except mysql.connector.Error as err:
            print(f"Error executing {sql}: {err}")
    conn.commit()
    print("Migration finished.")
except Exception as e:
    print(f"Connection error: {e}")
