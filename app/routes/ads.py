from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import db, Ad, AdView
from app.services.wallet import WalletService
from datetime import datetime, timedelta
import random

bp = Blueprint('ads', __name__, url_prefix='/ads')

@bp.route('/available')
@login_required
def available():
    """Show available ads to watch"""
    # Get active ads that user hasn't watched in last 24 hours
    yesterday = datetime.utcnow() - timedelta(hours=24)
    
    # Get ads user watched recently
    recent_ad_ids = db.session.query(AdView.ad_id).filter(
        AdView.user_id == current_user.id,
        AdView.viewed_at > yesterday
    ).all()
    recent_ad_ids = [ad_id[0] for ad_id in recent_ad_ids]
    
    # Get available ads
    available_ads = Ad.query.filter(
        Ad.is_active == True,
        Ad.id.notin_(recent_ad_ids) if recent_ad_ids else True,
        Ad.expires_at > datetime.utcnow()
    ).all()
    
    # Shuffle ads for variety
    random.shuffle(available_ads)
    
    return render_template('available_ads.html', ads=available_ads)


@bp.route('/watch/<int:ad_id>')
@login_required
def watch(ad_id):
    """Watch an ad"""
    ad = Ad.query.get_or_404(ad_id)
    
    if not ad.is_active:
        flash('This ad is no longer available', 'error')
        return redirect(url_for('ads.available'))
    
    # Check if user already watched this ad recently
    yesterday = datetime.utcnow() - timedelta(hours=24)
    recent_view = AdView.query.filter(
        AdView.user_id == current_user.id,
        AdView.ad_id == ad_id,
        AdView.viewed_at > yesterday
    ).first()
    
    if recent_view:
        flash('You already watched this ad recently. Try again later.', 'info')
        return redirect(url_for('ads.available'))
    
    # Create ad view record
    ad_view = AdView(
        user_id=current_user.id,
        ad_id=ad_id,
        device_type=request.user_agent.platform
    )
    db.session.add(ad_view)
    db.session.commit()
    
    return render_template('watch_ad.html', ad=ad, ad_view=ad_view)


@bp.route('/complete/<int:ad_view_id>', methods=['POST'])
@login_required
def complete(ad_view_id):
    """Mark ad as completed and award MIGP"""
    ad_view = AdView.query.get_or_404(ad_view_id)
    
    # Verify ownership
    if ad_view.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    # Check if already completed
    if ad_view.completed:
        return jsonify({'error': 'Already completed'}), 400
    
    # Get watch duration from request
    watch_duration = request.json.get('watch_duration', 0)
    ad = ad_view.ad
    
    # Verify minimum watch time (80% of ad duration)
    min_watch_time = ad.duration_seconds * 0.8
    if watch_duration < min_watch_time:
        return jsonify({'error': 'Ad not watched long enough'}), 400
    
    # Mark as completed
    ad_view.completed = True
    ad_view.watch_duration = watch_duration
    ad_view.migp_earned = ad.migp_reward
    
    # Award MIGP
    wallet, transaction = WalletService.add_migp(
        current_user.id,
        ad.migp_reward,
        f'Watched ad: {ad.title}'
    )
    
    # Update ad spend
    ad.spent += ad.migp_reward * current_app.config['MIGP_TO_RAND']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'migp_earned': ad.migp_reward,
        'new_balance': wallet.balance,
        'rand_balance': wallet.balance_in_rands
    })


@bp.route('/skip/<int:ad_view_id>', methods=['POST'])
@login_required
def skip(ad_view_id):
    """User skipped the ad (no reward)"""
    ad_view = AdView.query.get_or_404(ad_view_id)
    
    if ad_view.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    # Just record that it was viewed but not completed
    ad_view.watch_duration = request.json.get('watch_duration', 0)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Ad skipped'})
