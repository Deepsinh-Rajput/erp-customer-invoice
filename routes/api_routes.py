# routes/api_routes.py
# REST API - returns JSON instead of HTML

from flask import Blueprint, jsonify, request
from models.customer import (get_all_customers, get_customer_by_id,
                              add_customer, update_customer, delete_customer)
from models.invoice import get_all_invoices, get_invoice_by_id, update_invoice_status

api_bp = Blueprint('api', __name__)

# ── API KEY CHECK ─────────────────────────────────────
# Simple security - every request must include this header:
# X-API-Key: erp-api-key-2024

def check_api_key():
    api_key = request.headers.get('X-API-Key')
    return api_key == 'erp-api-key-2024'


# ═══════════════════════════════════════════════════════
# CUSTOMER ENDPOINTS
# ═══════════════════════════════════════════════════════

# GET /api/customers → list all customers
@api_bp.route('/customers', methods=['GET'])
def api_customers():
    if not check_api_key():
        return jsonify({
            'success': False,
            'error': 'Unauthorized. Send X-API-Key header.'
        }), 401

    from app import mysql
    search = request.args.get('search')
    customers = get_all_customers(mysql, search)

    # Convert tuples to dictionaries
    # Tuples are hard to read — dicts become clean JSON
    data = []
    for c in customers:
        data.append({
            'id':         c[0],
            'name':       c[1],
            'email':      c[2],
            'phone':      c[3],
            'company':    c[4],
            'city':       c[5],
            'gst_number': c[6],
            'status':     c[7]
        })

    return jsonify({
        'success': True,
        'count':   len(data),
        'data':    data
    }), 200


# GET /api/customers/<id> → one customer
@api_bp.route('/customers/<int:customer_id>', methods=['GET'])
def api_customer_detail(customer_id):
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    from app import mysql
    customer = get_customer_by_id(mysql, customer_id)

    if not customer:
        return jsonify({
            'success': False,
            'error': f'Customer {customer_id} not found'
        }), 404

    return jsonify({
        'success': True,
        'data': {
            'id':         customer[0],
            'name':       customer[1],
            'email':      customer[2],
            'phone':      customer[3],
            'company':    customer[4],
            'city':       customer[5],
            'gst_number': customer[6],
            'status':     customer[7]
        }
    }), 200


# POST /api/customers → create new customer
@api_bp.route('/customers', methods=['POST'])
def api_customer_create():
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    # Get JSON body from request
    data = request.get_json()

    # Validate required field
    if not data or not data.get('name'):
        return jsonify({
            'success': False,
            'error': 'name is required'
        }), 400

    from app import mysql
    add_customer(
        mysql,
        data.get('name'),
        data.get('email', ''),
        data.get('phone', ''),
        data.get('company', ''),
        data.get('city', ''),
        data.get('gst_number', '')
    )

    return jsonify({
        'success': True,
        'message': 'Customer created successfully'
    }), 201


# PUT /api/customers/<id> → update customer
@api_bp.route('/customers/<int:customer_id>', methods=['PUT'])
def api_customer_update(customer_id):
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    from app import mysql
    customer = get_customer_by_id(mysql, customer_id)

    if not customer:
        return jsonify({
            'success': False,
            'error': f'Customer {customer_id} not found'
        }), 404

    data = request.get_json()

    # Use existing values if not provided in request
    update_customer(
        mysql,
        customer_id,
        data.get('name',       customer[1]),
        data.get('email',      customer[2]),
        data.get('phone',      customer[3]),
        data.get('company',    customer[4]),
        data.get('city',       customer[5]),
        data.get('gst_number', customer[6]),
        data.get('status',     customer[7])
    )

    return jsonify({
        'success': True,
        'message': 'Customer updated successfully'
    }), 200


# DELETE /api/customers/<id> → delete customer
@api_bp.route('/customers/<int:customer_id>', methods=['DELETE'])
def api_customer_delete(customer_id):
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    from app import mysql
    customer = get_customer_by_id(mysql, customer_id)

    if not customer:
        return jsonify({
            'success': False,
            'error': f'Customer {customer_id} not found'
        }), 404

    delete_customer(mysql, customer_id)

    return jsonify({
        'success': True,
        'message': f'Customer {customer_id} deleted'
    }), 200


# ═══════════════════════════════════════════════════════
# INVOICE ENDPOINTS
# ═══════════════════════════════════════════════════════

# GET /api/invoices → list all invoices
@api_bp.route('/invoices', methods=['GET'])
def api_invoices():
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    from app import mysql
    status = request.args.get('status')
    invoices = get_all_invoices(mysql, status)

    data = []
    for inv in invoices:
        data.append({
            'id':             inv[0],
            'invoice_number': inv[1],
            'customer_id':    inv[2],
            'customer_name':  inv[12],
            'issue_date':     str(inv[3]),
            'due_date':       str(inv[4]),
            'subtotal':       float(inv[5]),
            'tax_percent':    float(inv[6]),
            'tax_amount':     float(inv[7]),
            'total_amount':   float(inv[8]),
            'status':         inv[9]
        })

    return jsonify({
        'success': True,
        'count':   len(data),
        'data':    data
    }), 200


# GET /api/invoices/<id> → one invoice with items
@api_bp.route('/invoices/<int:invoice_id>', methods=['GET'])
def api_invoice_detail(invoice_id):
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    from app import mysql
    invoice, items = get_invoice_by_id(mysql, invoice_id)

    if not invoice:
        return jsonify({
            'success': False,
            'error': f'Invoice {invoice_id} not found'
        }), 404

    items_data = []
    for item in items:
        items_data.append({
            'description': item[2],
            'quantity':    item[3],
            'unit_price':  float(item[4]),
            'total':       float(item[5])
        })

    return jsonify({
        'success': True,
        'data': {
            'invoice_number': invoice[1],
            'customer_name':  invoice[11],
            'issue_date':     str(invoice[3]),
            'due_date':       str(invoice[4]),
            'subtotal':       float(invoice[5]),
            'tax_percent':    float(invoice[6]),
            'tax_amount':     float(invoice[7]),
            'total_amount':   float(invoice[8]),
            'status':         invoice[9],
            'notes':          invoice[10],
            'items':          items_data
        }
    }), 200


# PATCH /api/invoices/<id>/status → update status only
@api_bp.route('/invoices/<int:invoice_id>/status', methods=['PATCH'])
def api_invoice_status(invoice_id):
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    data = request.get_json()
    new_status = data.get('status')

    valid = ['Draft', 'Sent', 'Paid', 'Overdue']
    if new_status not in valid:
        return jsonify({
            'success': False,
            'error': f'Status must be one of {valid}'
        }), 400

    from app import mysql
    update_invoice_status(mysql, invoice_id, new_status)

    return jsonify({
        'success': True,
        'message': f'Status updated to {new_status}'
    }), 200


# ═══════════════════════════════════════════════════════
# DASHBOARD STATS
# ═══════════════════════════════════════════════════════

@api_bp.route('/dashboard/stats', methods=['GET'])
def api_stats():
    if not check_api_key():
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401

    from app import mysql
    cur = mysql.connection.cursor()

    cur.execute("SELECT COUNT(*) FROM customers WHERE status='Active'")
    total_customers = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM invoices")
    total_invoices = cur.fetchone()[0]

    cur.execute("""
        SELECT COALESCE(SUM(total_amount), 0) 
        FROM invoices WHERE status='Paid'
    """)
    total_revenue = float(cur.fetchone()[0])

    cur.execute("SELECT COUNT(*) FROM invoices WHERE status='Overdue'")
    overdue_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM invoices WHERE status='Paid'")
    paid_count = cur.fetchone()[0]

    cur.close()

    return jsonify({
        'success': True,
        'data': {
            'total_customers': total_customers,
            'total_invoices':  total_invoices,
            'total_revenue':   total_revenue,
            'overdue_invoices': overdue_count,
            'paid_invoices':   paid_count
        }
    }), 200