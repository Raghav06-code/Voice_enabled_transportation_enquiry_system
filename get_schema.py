import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Raghav#7612",
        database="DBMS"
    )
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    with open("schema.txt", "w") as f:
        for (table_name,) in tables:
            f.write(f"--- Table: {table_name} ---\n")
            cursor.execute(f"DESCRIBE {table_name}")
            for row in cursor.fetchall():
                f.write(str(row) + "\n")
            f.write("\n")
    print("Schema dumped successfully.")
except Exception as e:
    print(f"Error: {e}")
