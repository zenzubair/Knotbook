from app import mysql
import MySQLdb.cursors

class Booking:
    def __init__(self, booking_id=None, booking_user_id=None, booking_event_id = None, quantity=None, created_at=None, booking_date=None , booking_status= None, user_id=None, username=None, email=None, phone=None, img_url=None, user_status=None, event_id=None, event_name=None, description=None , venue=None, price=None , event_status=None , category_name=None):
        self.booking_id = booking_id
        self.booking_user_id = booking_user_id
        self.booking_event_id = booking_event_id
        self.booking_date = booking_date
        self.booking_status = booking_status
        self.quantity = quantity
        self.created_at = created_at
        self.user_id = user_id
        self.username = username
        self.email=email
        self.phone=phone
        self.img_url = img_url
        self.user_status = user_status
        self.event_id = event_id
        self.event_name = event_name
        self.description = description
        self.venue = venue
        self.price = price
        self.event_status = event_status
        self.category_name = category_name

    def save(self):
        cur = mysql.connection.cursor()

        # 1. Insert booking
        cur.execute("""
            INSERT INTO bookings (user_id, event_id, quantity, status, created_at)
            VALUES (%s, %s, %s, %s, NOW())
        """, (self.user_id, self.event_id, self.quantity, "Booked"))

        # 2. Reduce available quantity in events table
        cur.execute("""
            UPDATE events
            SET available_seats = available_seats - %s
            WHERE event_id = %s
        """, (self.quantity, self.event_id))

        # 3. Optional: If quantity reaches 0, update event status automatically
        cur.execute("""
            UPDATE events
            SET available_seats = 'Sold Out'
            WHERE event_id = %s AND available_seats <= 0
        """, (self.event_id,))

        mysql.connection.commit()
        cur.close()

    @staticmethod
    def get_by_user(user_id, offset=0, per_page=10):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT b.*, e.event_name, e.description, e.status AS event_status,
                e.price, e.img_url, c.category_name
            FROM bookings b
            JOIN events e ON b.event_id = e.event_id
            JOIN categories c ON e.category_id = c.category_id
            WHERE b.user_id = %s
            ORDER BY b.created_at DESC
            LIMIT %s OFFSET %s
        """
        cur.execute(query, (user_id, per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return rows
    
    @staticmethod
    def get_by_id(booking_id):
        cur = mysql.connection.cursor()
        query = """
            SELECT b.*, e.event_name, e.description, e.status AS event_status , e.price ,e.img_url, c.category_name
            FROM bookings b
            JOIN events e ON b.event_id = e.event_id
            JOIN categories c ON e.category_id = c.category_id
            WHERE b.booking_id = %s
        """
        cur.execute(query, (booking_id,))
        row = cur.fetchone()
        cur.close()
        return row
    
    @staticmethod
    def view_booking(booking_id):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
    SELECT 
                b.booking_id,
                b.user_id AS booking_user_id,
                b.event_id AS booking_event_id,
                b.created_at AS booking_date,
                b.status AS booking_status,
                b.quantity,

                u.user_id AS user_id,
                u.username,
                u.email,
                u.user_status,
                u.phone,

                e.event_id AS event_id,
                e.event_name,
                e.description,
                e.venue,
                e.status AS event_status,
                e.price,
                e.img_url,

                c.category_name

                FROM bookings b
                JOIN users u ON b.user_id = u.user_id
                JOIN events e ON b.event_id= e.event_id
                JOIN categories c ON e.category_id = c.category_id
                WHERE b.booking_id  = %s
        """
        cur.execute(query, (booking_id,))
        row = cur.fetchone()
        cur.close()
        return row
        
    @staticmethod
    def update_booking(booking_id, new_quantity, status):
        cur = mysql.connection.cursor()

        # Convert incoming quantity to integer
        new_quantity = int(new_quantity)

        # 1️⃣ Get old quantity and event_id
        cur.execute("""
            SELECT b.quantity, b.event_id, e.available_seats
            FROM bookings b
            JOIN events e ON b.event_id = e.event_id
            WHERE b.booking_id = %s
        """, (booking_id,))
        booking = cur.fetchone()

        old_quantity = int(booking['quantity'])
        event_id = booking['event_id']
        available_seats = int(booking['available_seats'])

        # 2️⃣ Calculate quantity difference
        difference = new_quantity - old_quantity

        # 3️⃣ Update event available seats
        if difference > 0:
            # increasing quantity → reduce seats
            if available_seats < difference:
                return False  # not enough seats
            cur.execute("""
                UPDATE events 
                SET available_seats = available_seats - %s
                WHERE event_id = %s
            """, (difference, event_id))
        elif difference < 0:
            # decreasing quantity → return seats
            cur.execute("""
                UPDATE events 
                SET available_seats = available_seats + %s
                WHERE event_id = %s
            """, (abs(difference), event_id))

        # 4️⃣ Update booking table
        cur.execute("""
            UPDATE bookings
            SET quantity = %s, status = %s
            WHERE booking_id = %s
        """, (new_quantity, status, booking_id))

        mysql.connection.commit()
        cur.close()
        return True

    @staticmethod
    def get_all(offset=0, per_page=10):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT 
                b.booking_id,
                b.user_id,
                b.event_id,
                b.created_at AS booking_date,
                b.status AS booking_status,
                u.username,
                e.event_name,
                e.description,
                e.status AS event_status
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN events e ON b.event_id = e.event_id
            ORDER BY b.booking_id DESC
            LIMIT %s OFFSET %s 
        """
        cur.execute(query, (per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return [Booking(**row) for row in rows]


    @staticmethod
    def booking_count():
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT COUNT(*) AS count FROM bookings")
        count = cur.fetchone()["count"]
        cur.close()
        return count
    
    @staticmethod
    def booking_count_by_user(user_id):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT COUNT(*) AS count FROM bookings WHERE user_id = %s", (user_id,))
        count = cur.fetchone()["count"]
        cur.close()
        return count
    
    @staticmethod
    def cancel_booking(booking_id):
        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE bookings
            SET status = 'Cancelled'
            WHERE booking_id = %s
        """, (booking_id,))
        mysql.connection.commit()
        cur.close()

    @staticmethod
    def delete_booking(booking_id):
        try:
            cur = mysql.connection.cursor()
            cur.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
            mysql.connection.commit()

            rows_deleted = cur.rowcount
            cur.close()
            return rows_deleted > 0  # ✅ Return True if something was deleted
        except Exception as e:
            print("Error deleting message:", e)
            return False