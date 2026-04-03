from flask import Flask, render_template, send_file
from flask_mysqldb import MySQL
from config import MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB, SECRET_KEY
import os

app = Flask(__name__)

app.config['MYSQL_HOST'] = MYSQL_HOST
app.config['MYSQL_USER'] = MYSQL_USER
app.config['MYSQL_PASSWORD'] = MYSQL_PASSWORD
app.config['MYSQL_DB'] = MYSQL_DB
app.config['SECRET_KEY'] = SECRET_KEY

mysql = MySQL(app)

from routes.customer_routes import customer_bp
from routes.invoice_routes import invoice_bp
from routes.api_routes import api_bp

app.register_blueprint(customer_bp)
app.register_blueprint(invoice_bp)
app.register_blueprint(api_bp, url_prefix='/api')

@app.route('/')
def dashboard():
    cur = mysql.connection.cursor()

    cur.execute("SELECT COUNT(*) FROM customers")
    total_customers = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM invoices")
    total_invoices = cur.fetchone()[0]

    cur.execute("""
        SELECT COALESCE(SUM(total_amount), 0)
        FROM invoices WHERE status='Paid'
    """)
    total_revenue = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM invoices WHERE status='Overdue'")
    overdue_count = cur.fetchone()[0]

    cur.close()

    return render_template('dashboard.html',
                           total_customers=total_customers,
                           total_invoices=total_invoices,
                           total_revenue=total_revenue,
                           overdue_count=overdue_count)


# ── EXPORT ROUTES ─────────────────────────────────────

@app.route('/export/invoices')
def export_invoices():
    from reports.export import export_invoices_excel
    filename = export_invoices_excel(mysql)
    return send_file(filename, as_attachment=True)


@app.route('/export/customers')
def export_customers():
    from reports.export import export_customers_csv
    filename = export_customers_csv(mysql)
    return send_file(filename, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)