from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from models.models import db, Transaction
from datetime import datetime, date, timedelta
from sqlalchemy import func, extract
from collections import defaultdict

report_bp = Blueprint('report', __name__)

@report_bp.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

@report_bp.route('/api/expense-by-category')
@login_required
def expense_by_category():
    # Get date range from query parameters
    period = request.args.get('period', 'month')
    
    today = date.today()
    
    if period == 'month':
        start_date = today.replace(day=1)
    elif period == 'year':
        start_date = today.replace(month=1, day=1)
    else:  # all time
        start_date = date(2000, 1, 1)
    
    # Query expenses by category
    results = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == 'expense',
        Transaction.date >= start_date,
        Transaction.date <= today
    ).group_by(Transaction.category).all()
    
    if not results:
        return jsonify({
            'labels': [],
            'data': [],
            'message': 'No expense data available for this period.'
        })
    
    labels = [r.category for r in results]
    data = [float(r.total) for r in results]
    
    return jsonify({
        'labels': labels,
        'data': data,
        'message': None
    })

@report_bp.route('/api/income-vs-expense')
@login_required
def income_vs_expense():
    # Get date range
    period = request.args.get('period', 'year')
    
    today = date.today()
    
    if period == 'year':
        # Last 12 months
        months_data = []
        labels = []
        
        for i in range(11, -1, -1):
            month_date = today - timedelta(days=30*i)
            month = month_date.month
            year = month_date.year
            
            income = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == current_user.id,
                Transaction.type == 'income',
                extract('month', Transaction.date) == month,
                extract('year', Transaction.date) == year
            ).scalar() or 0
            
            expense = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == current_user.id,
                Transaction.type == 'expense',
                extract('month', Transaction.date) == month,
                extract('year', Transaction.date) == year
            ).scalar() or 0
            
            months_data.append({
                'income': float(income),
                'expense': float(expense)
            })
            labels.append(month_date.strftime('%b %Y'))
    
    else:  # month - last 30 days
        days_data = []
        labels = []
        
        for i in range(29, -1, -1):
            day_date = today - timedelta(days=i)
            
            income = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == current_user.id,
                Transaction.type == 'income',
                Transaction.date == day_date
            ).scalar() or 0
            
            expense = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.user_id == current_user.id,
                Transaction.type == 'expense',
                Transaction.date == day_date
            ).scalar() or 0
            
            days_data.append({
                'income': float(income),
                'expense': float(expense)
            })
            labels.append(day_date.strftime('%m/%d'))
        
        months_data = days_data
    
    if not any(d['income'] > 0 or d['expense'] > 0 for d in months_data):
        return jsonify({
            'labels': [],
            'income': [],
            'expense': [],
            'message': 'No transaction data available for this period.'
        })
    
    return jsonify({
        'labels': labels,
        'income': [d['income'] for d in months_data],
        'expense': [d['expense'] for d in months_data],
        'message': None
    })