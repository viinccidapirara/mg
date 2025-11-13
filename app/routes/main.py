from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_required, current_user
from app.models import db, User, Ad, AdView, DailyStats
from datetime import datetime, date

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """Landing page - Captive portal entry"""
    # Check if user is already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    # Check if coming from captive portal redirect
    mac_address = request.args.get('mac')
    client_ip = request.remote_addr
    
    return render_template('index.html', 
                         mac=mac_address, 
                         ip=client_ip)

@bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    user = current_user
    wallet = user.wallet
    
    # Get recent transactions
    recent_transactions = user.transactions.order_by(
        db.desc('created_at')
    ).limit(10).all()
    
    # Get today's earnings
    today = date.today()
    today_earnings = db.session.query(
        db.func.sum(Transaction.amount)
    ).filter(
        Transaction.user_id == user.id,
        Transaction.type == 'earn',
        db.func.date(Transaction.created_at) == today
    ).scalar() or 0
    
    # Get ads watched today
    today_ad_views = AdView.query.filter(
        AdView.user_id == user.id,
        db.func.date(AdView.viewed_at) == today
    ).count()
    
    return render_template('dashboard.html',
                         user=user,
                         wallet=wallet,
                         recent_transactions=recent_transactions,
                         today_earnings=today_earnings,
                         today_ad_views=today_ad_views)

@bp.route('/how-it-works')
def how_it_works():
    """Explanation page"""
    return render_template('how_it_works.html')

@bp.route('/terms')
def terms():
    """Terms of service"""
    return render_template('terms.html')

@bp.route('/privacy')
def privacy():
    """Privacy policy"""
    return render_template('privacy.html')
