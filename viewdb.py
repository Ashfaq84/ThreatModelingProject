import sqlite3

def print_table(title, rows):
    print(f"\n=== {title} ===")
    if not rows:
        print("(no data)")
        return
    
    # Convert all values to string for formatting
    rows = [list(map(str, row)) for row in rows]

    # Calculate column widths
    col_widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]

    # Print each row with padded columns
    for row in rows:
        print(" | ".join(row[i].ljust(col_widths[i]) for i in range(len(row))))
    print()

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# List tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [t[0] for t in cursor.fetchall()]
print_table("Tables", [[t] for t in tables])

for table in tables:
    # Fetch column names
    cursor.execute(f"PRAGMA table_info({table});")
    col_info = cursor.fetchall()
    columns = [c[1] for c in col_info]
    print_table(f"{table} Columns", [[c] for c in columns])

    # Fetch first 5 rows
    cursor.execute(f"SELECT * FROM {table} LIMIT 5;")
    rows = cursor.fetchall()
    if rows:
        # Prepend column names as header row
        header = [col for col in columns]
        print_table(f"{table} First 5 Rows", [header] + rows)
    else:
        print(f"\n=== {table} First 5 Rows ===")
        print("(table is empty)\n")

conn.close()
