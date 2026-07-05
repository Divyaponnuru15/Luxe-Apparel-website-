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