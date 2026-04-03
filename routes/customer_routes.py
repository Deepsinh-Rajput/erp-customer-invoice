from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.customer import (get_all_customers, get_customer_by_id,
                              add_customer, update_customer, delete_customer)

customer_bp = Blueprint('customers', __name__)

@customer_bp.route('/customers')
def customer_list():
    search = request.args.get('search')
    from app import mysql
    customers = get_all_customers(mysql, search)
    return render_template('customers/list.html',
                           customers=customers,
                           search=search)

@customer_bp.route('/customers/<int:customer_id>')
def customer_detail(customer_id):
    from app import mysql
    customer = get_customer_by_id(mysql, customer_id)
    if not customer:
        flash('Customer not found', 'error')
        return redirect(url_for('customers.customer_list'))
    return render_template('customers/detail.html', customer=customer)

@customer_bp.route('/customers/add', methods=['GET', 'POST'])
def customer_add():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        company = request.form['company']
        city = request.form['city']
        gst_number = request.form['gst_number']
        from app import mysql
        add_customer(mysql, name, email, phone, company, city, gst_number)
        flash('Customer added successfully!', 'success')
        return redirect(url_for('customers.customer_list'))
    return render_template('customers/add.html')

@customer_bp.route('/customers/edit/<int:customer_id>', methods=['GET', 'POST'])
def customer_edit(customer_id):
    from app import mysql
    customer = get_customer_by_id(mysql, customer_id)
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        company = request.form['company']
        city = request.form['city']
        gst_number = request.form['gst_number']
        status = request.form['status']
        update_customer(mysql, customer_id, name, email,
                       phone, company, city, gst_number, status)
        flash('Customer updated successfully!', 'success')
        return redirect(url_for('customers.customer_list'))
    return render_template('customers/edit.html', customer=customer)

@customer_bp.route('/customers/delete/<int:customer_id>', methods=['POST'])
def customer_delete(customer_id):
    from app import mysql
    delete_customer(mysql, customer_id)
    flash('Customer deleted!', 'success')
    return redirect(url_for('customers.customer_list'))