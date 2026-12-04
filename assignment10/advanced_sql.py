import sqlite3

# Connect to a new SQLite database
with  sqlite3.connect("./db/lesson.db") as conn:  
    conn.execute("PRAGMA foreign_keys = 1")
    print("Database connected successfully.")
    cursor = conn.cursor()

# Task 1: Complex JOINs with Aggregation
    try: 
        cursor.execute("""
            SELECT o.order_id,
            SUM(p.price * l.quantity) AS total_price
            FROM orders AS o
            JOIN line_items AS l
            ON o.order_id = l.order_id
            JOIN products AS p
            ON l.product_id = p.product_id
            GROUP BY o.order_id
            ORDER BY o.order_id
            LIMIT 5
    
            """)
        for row in cursor.fetchall():
            print(row[0], row[1])

    except Exception:
        print("Unable to do task 1")
        raise

# Task 2: Understanding Subqueries
    try:

        cursor.execute("""
                SELECT c.customer_name,
               AVG(t.total_price) AS average_total_price
                FROM customers AS c
                LEFT JOIN (
                    SELECT o.customer_id AS customer_id_b,
                   SUM(p.price * l.quantity) AS total_price
                FROM orders AS o
                JOIN line_items AS l
                ON o.order_id = l.order_id
                JOIN products AS p
                ON l.product_id = p.product_id
                GROUP BY o.order_id
            ) AS t
             ON c.customer_id = t.customer_id_b
            GROUP BY c.customer_id
        """)

        for row in cursor.fetchall():
            print(row[0], row[1])

    except Exception:
        print("Unable to do task 2")
        raise


    # Task 3: An Insert Transaction Based on Data
    try: 
        cursor.execute(
            "SELECT customer_id FROM customers WHERE customer_name = ?",
            ("Perez and Sons",),
        )
        customer_id = cursor.fetchone()[0]

        cursor.execute(
            "SELECT employee_id FROM employees WHERE first_name = ? AND last_name = ?",
            ("Miranda", "Harris"),
        )
        employee_id = cursor.fetchone()[0]

        cursor.execute("SELECT product_id FROM products ORDER BY price ASC LIMIT 5")
        product_ids = [row[0] for row in cursor.fetchall()]
    except Exception:
            print("Unable to fetch customer ID / Employee ID / the least priced Product IDs ")
            raise

    try:
        cursor.execute(
            """
            INSERT INTO orders (customer_id, employee_id)
            VALUES (?, ?)
            RETURNING order_id
            """,
            (customer_id, employee_id),
        )
        order_id = cursor.fetchone()[0]

        for product_id in product_ids:
            cursor.execute(
                """
                INSERT INTO line_items (order_id, product_id, quantity)
                VALUES (?, ?, ?)
                """,
                (order_id, product_id, 10),
            )

        conn.commit()
        print(f"Order {order_id} created.")
    except Exception as e:
        conn.rollback()
        print("Transaction failed, rolled back:", e)
        raise

    # 3. Show the line items for the new order
    try:
        cursor.execute(
        """
        SELECT l.line_item_id, l.quantity, p.product_name
        FROM line_items AS l
        JOIN products AS p
          ON l.product_id = p.product_id
        WHERE l.order_id = ?
        """,
        (order_id,),
        )
        for line_item_id, quantity, product_name in cursor.fetchall():
            print(line_item_id, quantity, product_name)
    except Exception:
            print("Unable to do task 3")
            raise

    # Task 4: Aggregation with HAVING
    try:
        cursor.execute("""
            SELECT e.employee_id,
                   e.first_name,
                   e.last_name,
                   COUNT(o.order_id) AS order_count
            FROM employees AS e
            JOIN orders AS o
              ON e.employee_id = o.employee_id
            GROUP BY e.employee_id
            HAVING COUNT(o.order_id) > 5
        """)

        rows = cursor.fetchall()

        if not rows:
            print("No employees found with more than 5 orders.")
        else:
            for employee_id, first_name, last_name, order_count in rows:
                print(employee_id, first_name, last_name, order_count)
    except Exception:
                print("Unable to do task 4")
                raise


