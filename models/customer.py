# This file handles ALL database operations for customers
# Think of this as the "data layer" of our application

def get_all_customers(mysql, search=None):
    # Create cursor to run SQL
    cur = mysql.connection.cursor()
    
    if search:
        # If user searched something, filter results
        cur.execute("""
            SELECT * FROM customers 
            WHERE name LIKE %s 
            OR company LIKE %s 
            OR city LIKE %s
            ORDER BY created_at DESC
        """, (f'%{search}%', f'%{search}%', f'%{search}%'))
    else:
        # No search - return all customers
        cur.execute("SELECT * FROM customers ORDER BY created_at DESC")
    
    customers = cur.fetchall()  # get ALL rows
    cur.close()
    return customers


def get_customer_by_id(mysql, customer_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
    customer = cur.fetchone()  # get ONE row
    cur.close()
    return customer


def add_customer(mysql, name, email, phone, company, city, gst_number):
    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO customers (name, email, phone, company, city, gst_number)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (name, email, phone, company, city, gst_number))
    mysql.connection.commit()  # save changes to DB
    cur.close()


def update_customer(mysql, customer_id, name, email, phone, company, city, gst_number, status):
    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE customers 
        SET name=%s, email=%s, phone=%s, company=%s, 
            city=%s, gst_number=%s, status=%s
        WHERE id=%s
    """, (name, email, phone, company, city, gst_number, status, customer_id))
    mysql.connection.commit()  # save changes
    cur.close()


def delete_customer(mysql, customer_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM customers WHERE id = %s", (customer_id,))
    mysql.connection.commit()  # save changes
    cur.close()