from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models.models import db, Transaction, Budget
from datetime import datetime, date
from sqlalchemy import func, extract

transaction_bp = Blueprint('transaction', __name__)

EXPENSE_CATEGORIES = ['Food', 'Transportation', 'Entertainment', 'Shopping', 'Bills', 'Healthcare', 'Education', 'Other']
INCOME_CATEGORIES = ['Salary', 'Freelance', 'Investment', 'Gift', 'Other']

@transaction_bp.route('/')
@transaction_bp.route('/dashboard')
@login_required
def dashboard():
    # Get current month's data
    today = date.today()
    current_month = today.month
    current_year = today.year
    
    # Total income and expenses for current month
    total_income = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == 'income',
        extract('month', Transaction.date) == current_month,
        extract('year', Transaction.date) == current_year
    ).scalar() or 0
    
    total_expenses = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == 'expense',
        extract('month', Transaction.date) == current_month,
        extract('year', Transaction.date) == current_year
    ).scalar() or 0
    
    balance = total_income - total_expenses
    
    # Recent transactions
    recent_transactions = Transaction.query.filter_by(user_id=current_user.id)\
        .order_by(Transaction.date.desc(), Transaction.created_at.desc())\
        .limit(5).all()
    
    # Budget alerts
    budgets = Budget.query.filter_by(user_id=current_user.id).all()
    budget_alerts = []
    
    for budget in budgets:
        spent = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'expense',
            Transaction.category == budget.category,
            Transaction.date >= budget.start_date,
            Transaction.date <= budget.end_date
        ).scalar() or 0
        
        percentage = (spent / budget.amount * 100) if budget.amount > 0 else 0
        
        if percentage >= 90:
            budget_alerts.append({
                'category': budget.category,
                'percentage': round(percentage, 1),
                'spent': spent,
                'budget': budget.amount
            })
    
    return render_template('dashboard.html',
                         total_income=total_income,
                         total_expenses=total_expenses,
                         balance=balance,
                         recent_transactions=recent_transactions,
                         budget_alerts=budget_alerts)

@transaction_bp.route('/transactions')
@login_required
def transactions():
    # Get filter parameters
    transaction_type = request.args.get('type', 'all')
    category = request.args.get('category', 'all')
    sort_by = request.args.get('sort', 'date_desc')
    
    # Base query
    query = Transaction.query.filter_by(user_id=current_user.id)
    
    # Apply filters
    if transaction_type != 'all':
        query = query.filter_by(type=transaction_type)
    
    if category != 'all':
        query = query.filter_by(category=category)
    
    # Apply sorting
    if sort_by == 'date_desc':
        query = query.order_by(Transaction.date.desc())
    elif sort_by == 'date_asc':
        query = query.order_by(Transaction.date.asc())
    elif sort_by == 'amount_desc':
        query = query.order_by(Transaction.amount.desc())
    elif sort_by == 'amount_asc':
        query = query.order_by(Transaction.amount.asc())
    
    transactions = query.all()
    
    # Get unique categories for filter dropdown
    all_categories = db.session.query(Transaction.category)\
        .filter_by(user_id=current_user.id)\
        .distinct().all()
    categories = [cat[0] for cat in all_categories]
    
    return render_template('transactions.html',
                         transactions=transactions,
                         categories=categories,
                         expense_categories=EXPENSE_CATEGORIES,
                         income_categories=INCOME_CATEGORIES)

@transaction_bp.route('/transactions/add', methods=['POST'])
@login_required
def add_transaction():
    try:
        amount = float(request.form.get('amount'))
        date_str = request.form.get('date')
        trans_type = request.form.get('type')
        category = request.form.get('category')
        description = request.form.get('description', '').strip()
        
        # Validation
        if amount <= 0:
            flash('Amount must be positive.', 'danger')
            return redirect(url_for('transaction.transactions'))
        
        if trans_type not in ['income', 'expense']:
            flash('Invalid transaction type.', 'danger')
            return redirect(url_for('transaction.transactions'))
        
        trans_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        # Create transaction
        transaction = Transaction(
            user_id=current_user.id,
            amount=amount,
            date=trans_date,
            type=trans_type,
            category=category,
            description=description
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        flash('Transaction added successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error adding transaction. Please check your input.', 'danger')
    
    return redirect(url_for('transaction.transactions'))

@transaction_bp.route('/transactions/edit/<int:id>', methods=['POST'])
@login_required
def edit_transaction(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    try:
        transaction.amount = float(request.form.get('amount'))
        transaction.date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
        transaction.type = request.form.get('type')
        transaction.category = request.form.get('category')
        transaction.description = request.form.get('description', '').strip()
        
        db.session.commit()
        flash('Transaction updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error updating transaction.', 'danger')
    
    return redirect(url_for('transaction.transactions'))

@transaction_bp.route('/transactions/delete/<int:id>', methods=['POST'])
@login_required
def delete_transaction(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    try:
        db.session.delete(transaction)
        db.session.commit()
        flash('Transaction deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error deleting transaction.', 'danger')
    
    return redirect(url_for('transaction.transactions'))