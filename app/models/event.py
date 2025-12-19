from app import mysql
import MySQLdb.cursors

class Event:
    def __init__(self, event_id=None, category_id = None, event_name=None, description=None, date=None, venue=None, price=None, total_seats=None, available_seats=None, created_at=None, status=None , img_url=None):
        self.event_id = event_id
        self.category_id = category_id
        self.event_name = event_name
        self.description = description
        self.date = date
        self.venue = venue
        self.price = price
        self.total_seats = total_seats
        self.available_seats = available_seats
        self.created_at = created_at
        self.img_url = img_url
        self.status = status

    @staticmethod
    def get_all(offset=0, per_page=10):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT 
                e.event_id,
                ca.category_name,
                e.event_name,
                e.description,
                e.date,
                e.venue,
                e.price,
                e.total_seats, 
                e.created_at,
                e.status
            FROM events e
            JOIN categories ca ON e.category_id = ca.category_id
            ORDER BY e.event_id DESC
            LIMIT %s OFFSET %s
        """
        cur.execute(query, (per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return rows  # returns a list of dictionaries

    def save(self, return_id=False):
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO events (event_name, date, total_seats, available_seats, category_id, venue, price, description, status, img_url)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (self.event_name, self.date, self.total_seats, self.available_seats, self.category_id, self.venue, self.price, self.description, self.status, self.img_url))
        mysql.connection.commit()

        event_id = cur.lastrowid
        cur.close()
        if return_id:
            return event_id

    @staticmethod
    def update_image(event_id, img_url):
        cur = mysql.connection.cursor()
        cur.execute("UPDATE events SET img_url = %s WHERE event_id = %s", (img_url, event_id))
        mysql.connection.commit()
        cur.close()

    def delete(self):
        if not self.event_id:
            raise ValueError("Event ID is required to delete a event.")

        cur = mysql.connection.cursor()
        cur.execute("""
            DELETE FROM events
            WHERE event_id = %s
        """, (self.event_id,))
        mysql.connection.commit()
        cur.close()

    def get_event_detail(self,event_id):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT 
                e.event_id,
                e.category_id,
                ca.category_name,
                e.event_name,
                e.description,
                e.date,
                e.venue,
                e.price,
                e.total_seats, 
                e.available_seats, 
                e.created_at,
                e.img_url,
                e.status
            FROM events e
            JOIN categories ca ON e.category_id = ca.category_id
            WHERE e.event_id = %s
        """
        cur.execute(query, (event_id,))
        rows = cur.fetchone()
        cur.close()
        return rows  # returns a list of dictionaries
    
    def update(self, return_id=False):
        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE events
            SET event_name = %s, date = %s, total_seats = %s,  available_seats = %s, category_id = %s, venue = %s,  price = %s, description = %s, status = %s
            WHERE event_id = %s
        """, (
            self.event_name, self.date, self.total_seats, self.available_seats, self.category_id, self.venue, self.price, self.description, self.status, self.event_id  # <-- make sure your class has event_id
        ))

        mysql.connection.commit()
        cur.close()

        if return_id:
            return self.event_id
        
    @staticmethod
    def get_event_types(category_id, offset=0, per_page=20):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT 
                e.event_id,
                ca.category_name,
                e.event_name,
                e.description,
                e.date,
                e.venue,
                e.price,
                e.total_seats, 
                e.created_at,
                e.status,
                e.img_url
            FROM events e
            JOIN categories ca ON e.category_id = ca.category_id
            WHERE e.category_id = %s
            ORDER BY e.event_id DESC
            LIMIT %s OFFSET %s
        """

        cur.execute(query, (category_id, per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return rows  # returns a list of dictionaries
    
    def event_count():
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT COUNT(*) AS count FROM events")
        count = cur.fetchone()["count"]
        cur.close()
        return count
    
    @staticmethod
    def all_event_types(offset=0, per_page=20):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT 
                e.event_id,
                ca.category_name,
                e.event_name,
                e.description,
                e.date,
                e.venue,
                e.price,
                e.total_seats, 
                e.created_at,
                e.status,
                e.img_url
            FROM events e
            JOIN categories ca ON e.category_id = ca.category_id
            ORDER BY e.event_id DESC
            LIMIT %s OFFSET %s
        """

        cur.execute(query, (per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return rows