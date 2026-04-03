# models/invoice.py
from datetime import datetime

def generate_invoice_number(mysql):
    # Auto generate invoice number like INV-2026-0001
    cur = mysql.connection.cursor()
    year = datetime.now().year
    cur.execute("""
        SELECT COUNT(*) FROM invoices 
        WHERE YEAR(created_at) = %s
    """, (year,))
    count = cur.fetchone()[0] + 1
    cur.close()
    return f"INV-{year}-{count:04d}"
    # :04d means always 4 digits → 0001, 0002, 0010, 0100


def get_all_invoices(mysql, status=None):
    cur = mysql.connection.cursor()
    if status:
        cur.execute("""
            SELECT i.*, c.name as customer_name
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            WHERE i.status = %s
            ORDER BY i.created_at DESC
        """, (status,))
    else:
        cur.execute("""
            SELECT i.*, c.name as customer_name
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            ORDER BY i.created_at DESC
        """)
    invoices = cur.fetchall()
    cur.close()
    return invoices


def get_invoice_by_id(mysql, invoice_id):
    cur = mysql.connection.cursor()

    # Get invoice with customer details
    cur.execute("""
        SELECT i.*, c.name, c.email, c.phone, c.company, c.gst_number
        FROM invoices i
        JOIN customers c ON i.customer_id = c.id
        WHERE i.id = %s
    """, (invoice_id,))
    invoice = cur.fetchone()

    # Get all line items for this invoice
    cur.execute("""
        SELECT * FROM invoice_items 
        WHERE invoice_id = %s
    """, (invoice_id,))
    items = cur.fetchall()

    cur.close()
    return invoice, items


def create_invoice(mysql, customer_id, issue_date, due_date,
                   descriptions, quantities, unit_prices, notes):
    cur = mysql.connection.cursor()

    invoice_number = generate_invoice_number(mysql)

    # Calculate subtotal from all items
    subtotal = 0
    for i in range(len(descriptions)):
        subtotal += int(quantities[i]) * float(unit_prices[i])

    # Calculate GST
    tax_percent = 18.00
    tax_amount = subtotal * (tax_percent / 100)
    total_amount = subtotal + tax_amount

    # Insert invoice
    cur.execute("""
        INSERT INTO invoices (invoice_number, customer_id, issue_date,
                             due_date, subtotal, tax_percent,
                             tax_amount, total_amount, notes)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (invoice_number, customer_id, issue_date, due_date,
          subtotal, tax_percent, tax_amount, total_amount, notes))

    invoice_id = cur.lastrowid  # get the ID of invoice we just created

    # Insert each line item
    for i in range(len(descriptions)):
        qty = int(quantities[i])
        price = float(unit_prices[i])
        total = qty * price
        cur.execute("""
            INSERT INTO invoice_items 
            (invoice_id, description, quantity, unit_price, total)
            VALUES (%s, %s, %s, %s, %s)
        """, (invoice_id, descriptions[i], qty, price, total))

    mysql.connection.commit()
    cur.close()
    return invoice_id, invoice_number


def update_invoice_status(mysql, invoice_id, status):
    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE invoices SET status = %s WHERE id = %s
    """, (status, invoice_id))
    mysql.connection.commit()
    cur.close()


def get_all_customers_for_dropdown(mysql):
    # Used in invoice form to select customer
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT id, name, company FROM customers 
        WHERE status = 'Active'
    """)
    customers = cur.fetchall()
    cur.close()
    return customers