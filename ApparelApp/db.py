import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()


# ---------------------------
# DATABASE CONNECTION
# ---------------------------
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


# ---------------------------
# FETCH ALL PRODUCTS
# ---------------------------
def fetch_all_products():
    try:
        with get_connection() as con:
            with con.cursor() as cur:
                cur.execute("""
                    SELECT productid, productname, image
                    FROM addproduct
                """)
                return cur.fetchall()

    except Exception as e:
        print("fetch_all_products error:", e)
        return []


# ---------------------------
# FETCH PRODUCTS BY ID LIST
# ---------------------------
def fetch_product_images_by_ids(ids):
    try:
        if not ids:
            return []

        placeholders = ','.join(['%s'] * len(ids))

        query = f"""
            SELECT productid, image
            FROM addproduct
            WHERE productid IN ({placeholders})
        """

        with get_connection() as con:
            with con.cursor() as cur:
                cur.execute(query, tuple(ids))
                return cur.fetchall()

    except Exception as e:
        print("fetch_product_images_by_ids error:", e)
        return []


# ---------------------------
# FETCH PRODUCTS BY RANGE
# ---------------------------
def fetch_products_by_id_range(min_id=14):
    try:
        with get_connection() as con:
            with con.cursor() as cur:
                cur.execute("""
                    SELECT productid, productname, product_type, product_style
                    FROM addproduct
                    WHERE productid >= %s
                """, (min_id,))
                return cur.fetchall()

    except Exception as e:
        print("fetch_products_by_id_range error:", e)
        return []

# ---------------------------
# CHECK AVAILABLE STOCK
# ---------------------------
def check_available_stock(pid, quantity):

    with get_connection() as con:

        with con.cursor() as cur:

            cur.execute("""
                SELECT stock_quantity, reserved_quantity
                FROM addproduct
                WHERE productid=%s
            """, (pid,))

            row = cur.fetchone()

            if not row:
                return False

            stock = int(row[0])
            reserved = int(row[1])

            return (stock - reserved) >= quantity

# ---------------------------
# CREATE STOCK RESERVATION
# ---------------------------
def create_reservation(productid, user_id, quantity):

    try:

        with get_connection() as con:

            with con.cursor() as cur:

                # Increase reserved stock
                cur.execute("""
                    UPDATE addproduct
                    SET reserved_quantity = reserved_quantity + %s
                    WHERE productid=%s
                """, (quantity, productid))

                # Create reservation
                cur.execute("""
                    INSERT INTO stock_reservation
                    (productid, user_id, quantity)
                    VALUES (%s,%s,%s)
                """, (productid, user_id, quantity))

                con.commit()

                return True

    except Exception as e:
        print(e)
        return False
