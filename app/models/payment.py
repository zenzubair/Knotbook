from app import mysql

class Payment:
    def __init__(self, id=None, booking_id=None, amount=0, method="card", status="paid"):
        self.id = id
        self.booking_id = booking_id
        self.amount = amount
        self.method = method
        self.status = status

    def save(self):
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO payments (booking_id, amount, method, status)
            VALUES (%s, %s, %s, %s)
        """, (self.booking_id, self.amount, self.method, self.status))
        mysql.connection.commit()
        cur.close()
