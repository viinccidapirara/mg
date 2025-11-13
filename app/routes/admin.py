from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import db, User, Ad, Transaction, AdView, DailyStats
from app.services.airtime import AirtimeService
from functools import wraps
from datetime import datetime, timedelta, date

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/')
@login_required
@admin_required
def dashboard():
    """Admin dashboard"""
    # Get statistics
    total_users = User.query.count()
    active_today = User.query.filter(
        User.last_login >= datetime.utcnow() - timedelta(hours=24)
    ).count()
    
    total_ad_views = AdView.query.count()
    completed_views = AdView.query.filter_by(completed=True).count()
    
    total_transactions = Transaction.query.count()
    total_migp_earned = db.session.query(
        db.func.sum(Transaction.amount)
    ).filter(Transaction.type == 'earn').scalar() or 0
    
    total_airtime_redeemed = db.session.query(
        db.func.sum(Transaction.airtime_value)
    ).filter(
        Transaction.airtime_value.isnot(None),
        Transaction.airtime_status == 'completed'
    ).scalar() or 0
    
    # Check Africa's Talking balance
    airtime_service = AirtimeService()
    at_balance = airtime_service.check_balance()
    
    # Recent activity
    recent_users = User.query.order_by(db.desc(User.created_at)).limit(10).all()
    recent_transactions = Transaction.query.order_by(
        db.desc(Transaction.created_at)
    ).limit(20).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         active_today=active_today,
                         total_ad_views=total_ad_views,
                         completed_views=completed_views,
                         total_transactions=total_transactions,
                         total_migp_earned=total_migp_earned,
                         total_airtime_redeemed=total_airtime_redeemed,
                         at_balance=at_balance,
                         recent_users=recent_users,
                         recent_transactions=recent_transactions)


@bp.route('/ads')
@login_required
@admin_required
def ads_list():
    """List all ads"""
    ads = Ad.query.order_by(db.desc(Ad.created_at)).all()
    return render_template('admin/ads_list.html', ads=ads)


@bp.route('/ads/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_ad():
    """Create new ad"""
    if request.method == 'POST':
        ad = Ad(
            title=request.form.get('title'),
            description=request.form.get('description'),
            advertiser=request.form.get('advertiser'),
            ad_type=request.form.get('ad_type', 'image'),
            image_url=request.form.get('image_url'),
            video_url=request.form.get('video_url'),
            click_url=request.form.get('click_url'),
            migp_reward=float(request.form.get('migp_reward', 5.0)),
            duration_seconds=int(request.form.get('duration_seconds', 30)),
            budget=float(request.form.get('budget', 0)),
            is_active=True
        )
        
        # Set expiry date
        expires_in_days = int(request.form.get('expires_in_days', 30))
        ad.expires_at = datetime.utcnow() + timedelta(days=expires_in_days)
        
        db.session.add(ad)
        db.session.commit()
        
        flash('Ad created successfully!', 'success')
        return redirect(url_for('admin.ads_list'))
    
    return render_template('admin/create_ad.html')


@bp.route('/ads/<int:ad_id>/toggle')
@login_required
@admin_required
def toggle_ad(ad_id):
    """Toggle ad active status"""
    ad = Ad.query.get_or_404(ad_id)
    ad.is_active = not ad.is_active
    db.session.commit()
    
    status = 'activated' if ad.is_active else 'deactivated'
    flash(f'Ad {status}', 'success')
    return redirect(url_for('admin.ads_list'))


@bp.route('/users')
@login_required
@admin_required
def users_list():
    """List all users"""
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(db.desc(User.created_at)).paginate(
        page=page, per_page=50
    )
    return render_template('admin/users_list.html', users=users)


@bp.route('/users/<int:user_id>')
@login_required
@admin_required
def user_detail(user_id):
    """View user details"""
    user = User.query.get_or_404(user_id)
    transactions = user.transactions.order_by(
        db.desc(Transaction.created_at)
    ).limit(50).all()
    ad_views = user.ad_views.order_by(
        db.desc(AdView.viewed_at)
    ).limit(50).all()
    
    return render_template('admin/user_detail.html',
                         user=user,
                         transactions=transactions,
                         ad_views=ad_views)
