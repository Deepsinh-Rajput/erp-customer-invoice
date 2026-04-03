import pandas as pd
from datetime import datetime

def export_invoices_excel(mysql):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT 
            i.invoice_number,
            c.name as customer,
            c.company,
            i.issue_date,
            i.due_date,
            i.subtotal,
            i.tax_percent,
            i.tax_amount,
            i.total_amount,
            i.status
        FROM invoices i
        JOIN customers c ON i.customer_id = c.id
        ORDER BY i.created_at DESC
    """)
    rows = cur.fetchall()
    cur.close()

    # Convert to Pandas DataFrame
    df = pd.DataFrame(rows, columns=[
        'Invoice Number', 'Customer', 'Company',
        'Issue Date', 'Due Date', 'Subtotal (₹)',
        'Tax %', 'Tax Amount (₹)', 'Total (₹)', 'Status'
    ])

    # Add summary stats using Pandas
    total_revenue = df[df['Status'] == 'Paid']['Total (₹)'].sum()
    overdue_amount = df[df['Status'] == 'Overdue']['Total (₹)'].sum()
    total_invoices = len(df)

    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'invoice_report_{timestamp}.xlsx'

    # Write to Excel with formatting
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        # Main data sheet
        df.to_excel(writer, sheet_name='Invoices', index=False)

        # Summary sheet
        summary_data = {
            'Metric': [
                'Total Invoices',
                'Total Revenue (Paid)',
                'Overdue Amount',
                'Draft Invoices',
                'Sent Invoices'
            ],
            'Value': [
                total_invoices,
                f'₹{total_revenue:,.2f}',
                f'₹{overdue_amount:,.2f}',
                len(df[df['Status'] == 'Draft']),
                len(df[df['Status'] == 'Sent'])
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)

    return filename


def export_customers_csv(mysql):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT 
            id, name, email, phone,
            company, city, gst_number, status, created_at
        FROM customers
        ORDER BY created_at DESC
    """)
    rows = cur.fetchall()
    cur.close()

    df = pd.DataFrame(rows, columns=[
        'ID', 'Name', 'Email', 'Phone',
        'Company', 'City', 'GST Number', 'Status', 'Created At'
    ])

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'customers_{timestamp}.csv'
    df.to_csv(filename, index=False)

    return filename