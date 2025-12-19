from app import mysql
import MySQLdb.cursors

class Category:
    def __init__(self, category_id = None , category_name=None, category_status=None, ):
        self.category_id = category_id
        self.category_name = category_name
        self.category_status = category_status

    @staticmethod
    def get_all(offset=0, per_page=10):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT * From categories
            ORDER BY category_id DESC
            LIMIT %s OFFSET %s
        """
        cur.execute(query, (per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return [Category(**row) for row in rows]

    def save(self):
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO categories (category_name)
            VALUES (%s)
        """, (self.category_name,))
        mysql.connection.commit()
        cur.close()

    def category_detail(self):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = "SELECT * FROM categories WHERE category_id = %s"
        cur.execute(query, (self.category_id,))
        row = cur.fetchone()
        cur.close()
        return row
    
    def update(self):
        cur = mysql.connection.cursor()
        cur.execute("UPDATE categories SET category_name = %s WHERE category_id = %s", (self.category_name, self.category_id))
        mysql.connection.commit()
        cur.close()

    def delete(self):
        if not self.category_id:
            raise ValueError("Category ID is required to delete a category.")

        cur = mysql.connection.cursor()
        cur.execute("""
            DELETE FROM categories WHERE category_id = %s
        """, (self.category_id,))
        mysql.connection.commit()
        cur.close()
    
    def category_count():
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT COUNT(*) AS count FROM categories")
        count = cur.fetchone()["count"]
        cur.close()
        return count
