import sqlite3


# ---------- Helper functions (Task 3) ----------
# Every add_ function follows the same pattern:
#   1. look up related ids (if any)
#   2. check whether the entry already exists
#   3. insert inside try/except, and print what happened

def get_publisher_id(cursor, name):
    cursor.execute("SELECT publisher_id FROM publishers WHERE name = ?", (name,))
    row = cursor.fetchone()
    return row[0] if row else None


def add_publisher(cursor, name):
    if get_publisher_id(cursor, name) is not None:
        print(f"Publisher '{name}' already exists, skipped.")
        return
    try:
        cursor.execute("INSERT INTO publishers (name) VALUES (?)", (name,))
        print(f"Added publisher: {name}")
    except sqlite3.IntegrityError as e:
        print(f"Could not add publisher '{name}': {e}")


def get_magazine_id(cursor, name):
    cursor.execute("SELECT magazine_id FROM magazines WHERE name = ?", (name,))
    row = cursor.fetchone()
    return row[0] if row else None


def add_magazine(cursor, name, publisher_name):
    publisher_id = get_publisher_id(cursor, publisher_name)
    if publisher_id is None:
        print(f"Publisher '{publisher_name}' not found, so '{name}' was not added.")
        return
    if get_magazine_id(cursor, name) is not None:
        print(f"Magazine '{name}' already exists, skipped.")
        return
    try:
        cursor.execute(
            "INSERT INTO magazines (name, publisher_id) VALUES (?, ?)",
            (name, publisher_id))
        print(f"Added magazine: {name}")
    except sqlite3.IntegrityError as e:
        print(f"Could not add magazine '{name}': {e}")


def get_subscriber_id(cursor, name, address):
    cursor.execute(
        "SELECT subscriber_id FROM subscribers WHERE name = ? AND address = ?",
        (name, address))
    row = cursor.fetchone()
    return row[0] if row else None


def add_subscriber(cursor, name, address):
    # names and addresses may repeat on their own, but the pair may not
    if get_subscriber_id(cursor, name, address) is not None:
        print(f"Subscriber '{name}' at '{address}' already exists, skipped.")
        return
    try:
        cursor.execute(
            "INSERT INTO subscribers (name, address) VALUES (?, ?)",
            (name, address))
        print(f"Added subscriber: {name}")
    except sqlite3.IntegrityError as e:
        print(f"Could not add subscriber '{name}': {e}")


def add_subscription(cursor, subscriber_name, address, magazine_name, expiration_date):
    subscriber_id = get_subscriber_id(cursor, subscriber_name, address)
    if subscriber_id is None:
        print(f"Subscriber '{subscriber_name}' at '{address}' not found, subscription skipped.")
        return
    magazine_id = get_magazine_id(cursor, magazine_name)
    if magazine_id is None:
        print(f"Magazine '{magazine_name}' not found, subscription skipped.")
        return
    cursor.execute(
        "SELECT 1 FROM subscriptions WHERE subscriber_id = ? AND magazine_id = ?",
        (subscriber_id, magazine_id))
    if cursor.fetchone():
        print(f"{subscriber_name} is already subscribed to {magazine_name}, skipped.")
        return
    try:
        cursor.execute(
            "INSERT INTO subscriptions (subscriber_id, magazine_id, expiration_date) "
            "VALUES (?, ?, ?)",
            (subscriber_id, magazine_id, expiration_date))
        print(f"Added subscription: {subscriber_name} -> {magazine_name}")
    except sqlite3.IntegrityError as e:
        print(f"Could not add subscription: {e}")


# ---------- Main program ----------
conn = None
try:
    # Task 1: Create a New SQLite Database
    with sqlite3.connect("../db/magazines.db") as conn:
        conn.execute("PRAGMA foreign_keys = 1")
        print("Database created and connected successfully.")
        cursor = conn.cursor()

        # Task 2: Define Database Structure
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS publishers (
            publisher_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS magazines (
            magazine_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            publisher_id INTEGER,
            FOREIGN KEY (publisher_id) REFERENCES publishers(publisher_id)
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            subscriber_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            subscription_id INTEGER PRIMARY KEY,
            subscriber_id INTEGER NOT NULL,
            magazine_id INTEGER NOT NULL,
            expiration_date TEXT NOT NULL,
            FOREIGN KEY (subscriber_id) REFERENCES subscribers(subscriber_id),
            FOREIGN KEY (magazine_id) REFERENCES magazines(magazine_id)
        )
        """)
        print("Tables created successfully.")

        # Task 3: Populate Tables with Data
        add_publisher(cursor, "Conde Nast")
        add_publisher(cursor, "Hearst")
        add_publisher(cursor, "Meredith")

        add_magazine(cursor, "Wired", "Conde Nast")
        add_magazine(cursor, "The New Yorker", "Conde Nast")
        add_magazine(cursor, "Esquire", "Hearst")
        add_magazine(cursor, "Good Housekeeping", "Hearst")

        add_subscriber(cursor, "Alice Johnson", "12 Oak Street")
        add_subscriber(cursor, "Bob Smith", "45 Pine Avenue")
        add_subscriber(cursor, "Carol White", "78 Maple Road")
        add_subscriber(cursor, "Alice Johnson", "99 Birch Lane")

        add_subscription(cursor, "Alice Johnson", "12 Oak Street", "Wired", "2027-01-31")
        add_subscription(cursor, "Alice Johnson", "12 Oak Street", "Esquire", "2027-03-15")
        add_subscription(cursor, "Bob Smith", "45 Pine Avenue", "The New Yorker", "2026-12-31")
        add_subscription(cursor, "Carol White", "78 Maple Road", "Good Housekeeping", "2027-06-30")
        conn.commit()
        print("Data committed.")

        # Task 4: Write SQL Queries
        print("\nAll subscribers:")
        cursor.execute("SELECT * FROM subscribers")
        for row in cursor.fetchall():
            print(row)

        print("\nMagazines sorted by name:")
        cursor.execute("SELECT * FROM magazines ORDER BY name")
        for row in cursor.fetchall():
            print(row)

        publisher_name = "Conde Nast"
        print(f"\nMagazines published by {publisher_name}:")
        cursor.execute("""
            SELECT magazines.name, publishers.name
            FROM magazines
            JOIN publishers ON magazines.publisher_id = publishers.publisher_id
            WHERE publishers.name = ?
        """, (publisher_name,))
        for row in cursor.fetchall():
            print(row)

except sqlite3.Error as e:
    print(f"Database error: {type(e).__name__}: {e}")
finally:
    if conn is not None:
        conn.close()