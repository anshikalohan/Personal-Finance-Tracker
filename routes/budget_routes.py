from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models.models import db, Budget, Transaction
from datetime import datetime, date, timedelta
from sqlalchemy import func
from dateutil.relativedelta import relativedelta

budget_bp = Blueprint('budget', __name__)

EXPENSE_CATEGORIES = ['Food', 'Transportation', 'Entertainment', 'Shopping', 'Bills', 'Healthcare', 'Education', 'Other']

@budget_bp.route('/budgets')
@login_required
def budgets():
    budgets = Budget.query.filter_by(user_id=current_user.id)\
        .order_by(Budget.created_at.desc()).all()
    
    # Calculate spending for each budget
    budget_data = []
    for budget in budgets:
        spent = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'expense',
            Transaction.category == budget.category,
            Transaction.date >= budget.start_date,
            Transaction.date <= budget.end_date
        ).scalar() or 0
        
        percentage = (spent / budget.amount * 100) if budget.amount > 0 else 0
        remaining = budget.amount - spent
        
        budget_data.append({
            'budget': budget,
            'spent': spent,
            'remaining': remaining,
            'percentage': round(percentage, 1)
        })
    
    return render_template('budgets.html',
                         budget_data=budget_data,
                         categories=EXPENSE_CATEGORIES)

@budget_bp.route('/budgets/add', methods=['POST'])
@login_required
def add_budget():
    try:
        category = request.form.get('category')
        amount = float(request.form.get('amount'))
        period = request.form.get('period')
        
        # Validation
        if amount <= 0:
            flash('Budget amount must be positive.', 'danger')
            return redirect(url_for('budget.budgets'))
        
        if period not in ['monthly', 'yearly']:
            flash('Invalid period.', 'danger')
            return redirect(url_for('budget.budgets'))
        
        # Calculate dates
        today = date.today()
        start_date = today.replace(day=1)
        
        if period == 'monthly':
            end_date = (start_date + relativedelta(months=1)) - timedelta(days=1)
        else:  # yearly
            end_date = start_date.replace(month=12, day=31)
        
        # Check if budget already exists for this category and period
        existing = Budget.query.filter_by(
            user_id=current_user.id,
            category=category,
            start_date=start_date,
            end_date=end_date
        ).first()
        
        if existing:
            flash('Budget already exists for this category and period.', 'warning')
            return redirect(url_for('budget.budgets'))
        
        # Create budget
        budget = Budget(
            user_id=current_user.id,
            category=category,
            amount=amount,
            period=period,
            start_date=start_date,
            end_date=end_date
        )
        
        db.session.add(budget)
        db.session.commit()
        
        flash('Budget created successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error creating budget. Please check your input.', 'danger')
    
    return redirect(url_for('budget.budgets'))

@budget_bp.route('/budgets/edit/<int:id>', methods=['POST'])
@login_required
def edit_budget(id):
    budget = Budget.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    try:
        budget.amount = float(request.form.get('amount'))
        
        if budget.amount <= 0:
            flash('Budget amount must be positive.', 'danger')
            return redirect(url_for('budget.budgets'))
        
        db.session.commit()
        flash('Budget updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error updating budget.', 'danger')
    
    return redirect(url_for('budget.budgets'))

@budget_bp.route('/budgets/delete/<int:id>', methods=['POST'])
@login_required
def delete_budget(id):
    budget = Budget.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    
    try:
        db.session.delete(budget)
        db.session.commit()
        flash('Budget deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error deleting budget.', 'danger')
    
    return redirect(url_for('budget.budgets'))