from app import mysql
import MySQLdb.cursors

class User:
    def __init__(self, user_id=None, username=None, email=None, phone=None, password=None, role=None , user_status=None, user_img_url = None ,created_at=None ):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.phone = phone
        self.password = password
        self.user_status = user_status
        self.role = role
        self.user_img_url = user_img_url
        self.created_at = created_at


    def save(self):
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO users (username, email, phone, password, role , user_status , user_img_url)
            VALUES (%s, %s, %s, %s, %s , %s)
        """, (self.username, self.email, self.phone, self.password, self.role, self.user_status , self.user_img_url))
        mysql.connection.commit()
        cur.close()

    
    @staticmethod
    def get_by_email(email):
        cur = mysql.connection.cursor()
        cur.execute("SELECT user_id, username, email, password, role , user_status , user_img_url FROM users WHERE email = %s", (email,))
        result = cur.fetchone()
        cur.close()
        if result:
            return result
            
        return None

    def all_users(offset=0, per_page=10):
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        query = """
            SELECT * FROM users
            Order By user_id DESC LIMIT %s OFFSET %s
        """
        cur.execute(query, (per_page, offset))
        rows = cur.fetchall()
        cur.close()
        return [User(**row) for row in rows]
    
    @staticmethod
    def user_count():
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT COUNT(*) AS count FROM users")
        count = cur.fetchone()["count"]
        cur.close()
        return count
    
    @staticmethod
    def get_by_id(user_id):
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
        result = cur.fetchone()
        cur.close()
        if result:
            return result
            
        return None
    
    @staticmethod
    def update_user(user_id, role, user_status):
        try:
            cur = mysql.connection.cursor()
            cur.execute(""" UPDATE users SET role = %s, user_status = %s WHERE user_id = %s """, (role, user_status, user_id))
            mysql.connection.commit()
            rows_updated = cur.rowcount
            cur.close()
            return rows_updated > 0  # ✅ Return True if something was updated
        except Exception as e:
            print("Error updating user:", e)
            return False
        
    @staticmethod
    def profile_update(user_id, username, email , phone, password , img_url):
        try:
            cur = mysql.connection.cursor()
            cur.execute(""" UPDATE users SET username = %s , email = %s , phone = %s , password = %s , user_img_url = %s WHERE user_id = %s """, ( username, email , phone, password , img_url, user_id))
            mysql.connection.commit()
            rows_updated = cur.rowcount
            cur.close()
            return rows_updated > 0  # ✅ Return True if something was updated
        except Exception as e:
            print("Error updating user:", e)
            return False
    
    @staticmethod
    def delete_user(user_id):
        try:
            cur = mysql.connection.cursor()
            cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
            mysql.connection.commit()
            rows_deleted = cur.rowcount
            cur.close()
            return rows_deleted > 0  # ✅ Return True if something was deleted
        except Exception as e:
            print("Error deleting user:", e)
            return False
        
