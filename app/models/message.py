from app import mysql
import MySQLdb.cursors

class Message:
    def __init__(self, message_id=None, username=None, email = None , subject=None, message=None, status = None , created_at=None):
        self.message_id = message_id
        self.username = username
        self.email = email
        self.subject = subject
        self.status = status
        self.message = message
        self.created_at = created_at

    @staticmethod
    def send_message(username, email, subject, message):
        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO contact (username, email, subject, message)
                VALUES (%s, %s, %s, %s)
            """, (username, email, subject, message))
            mysql.connection.commit()
            cur.close()
            return True
        except Exception as e:
            print("❗[DB ERROR] Could not insert message:", e)
            return False
    
    @staticmethod
    def get_all_messages(offset=0, per_page=10):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT * FROM contact
            LIMIT %s OFFSET %s
        """
        cur.execute(query, (per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return [Message(**row) for row in rows]
    
    @staticmethod
    def get_message_by_id(message_id):
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM contact WHERE message_id = %s", (message_id,))
        result = cur.fetchone()
        cur.close()
        if result:
            return result
            
        return None
    
    @staticmethod
    def delete_message(message_id):
        try:
            cur = mysql.connection.cursor()
            cur.execute("DELETE FROM contact WHERE message_id = %s", (message_id,))
            mysql.connection.commit()
            rows_deleted = cur.rowcount
            cur.close()
            return rows_deleted > 0  # ✅ Return True if something was deleted
        except Exception as e:
            print("Error deleting message:", e)
            return False
        
    @staticmethod
    def update_message(message_id, subject, status, message):
        try:
            cur = mysql.connection.cursor()
            cur.execute(""" UPDATE contact SET subject = %s, message = %s, status = %s WHERE message_id = %s """, (subject, message, status, message_id))
            mysql.connection.commit()
            rows_updated = cur.rowcount
            cur.close()
            return rows_updated > 0  # ✅ Return True if something was updated
        except Exception as e:
            print("Error updating message:", e)
            return False
        
    @staticmethod
    def message_count():
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT COUNT(*) AS count FROM contact")
        count = cur.fetchone()["count"]
        cur.close()
        return count



