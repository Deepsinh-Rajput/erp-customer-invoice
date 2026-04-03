# routes/invoice_routes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.invoice import (get_all_invoices, get_invoice_by_id,
                             create_invoice, update_invoice_status,
                             get_all_customers_for_dropdown)

invoice_bp = Blueprint('invoices', __name__)


# ── READ: All invoices ────────────────────────────────
@invoice_bp.route('/invoices')
def invoice_list():
    status = request.args.get('status')  # filter by status
    from app import mysql
    invoices = get_all_invoices(mysql, status)
    return render_template('invoices/list.html',
                           invoices=invoices,
                           selected_status=status)


# ── READ: Single invoice detail ───────────────────────
@invoice_bp.route('/invoices/<int:invoice_id>')
def invoice_detail(invoice_id):
    from app import mysql
    invoice, items = get_invoice_by_id(mysql, invoice_id)
    if not invoice:
        flash('Invoice not found', 'error')
        return redirect(url_for('invoices.invoice_list'))
    return render_template('invoices/detail.html',
                           invoice=invoice,
                           items=items)


# ── CREATE: New invoice ───────────────────────────────
@invoice_bp.route('/invoices/create', methods=['GET', 'POST'])
def invoice_create():
    from app import mysql
    customers = get_all_customers_for_dropdown(mysql)

    if request.method == 'POST':
        customer_id = request.form['customer_id']
        issue_date  = request.form['issue_date']
        due_date    = request.form['due_date']
        notes       = request.form['notes']

        # Get all line items from form
        # request.form.getlist gets multiple values
        # with same name from form
        descriptions = request.form.getlist('description')
        quantities   = request.form.getlist('quantity')
        unit_prices  = request.form.getlist('unit_price')

        # Validate at least one item exists
        if not descriptions or not descriptions[0]:
            flash('Add at least one item!', 'error')
            return render_template('invoices/create.html',
                                   customers=customers)

        invoice_id, invoice_number = create_invoice(
            mysql, customer_id, issue_date, due_date,
            descriptions, quantities, unit_prices, notes
        )

        flash(f'Invoice {invoice_number} created!', 'success')
        return redirect(url_for('invoices.invoice_detail',
                                invoice_id=invoice_id))

    return render_template('invoices/create.html',
                           customers=customers)


# ── UPDATE: Change invoice status ─────────────────────
@invoice_bp.route('/invoices/<int:invoice_id>/status', methods=['POST'])
def invoice_status(invoice_id):
    from app import mysql
    new_status = request.form['status']
    update_invoice_status(mysql, invoice_id, new_status)
    flash(f'Status updated to {new_status}!', 'success')
    return redirect(url_for('invoices.invoice_detail',
                            invoice_id=invoice_id))