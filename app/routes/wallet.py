from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import db, Transaction
from app.services.wallet import WalletService
from app.services.airtime import AirtimeService
from app.services.sms import SMSService
from datetime import datetime

bp = Blueprint('wallet', __name__, url_prefix='/wallet')

@bp.route('/')
@login_required
def index():
    """Wallet dashboard"""
    wallet = current_user.wallet
    
    # Get transaction history
    transactions = current_user.transactions.order_by(
        db.desc(Transaction.created_at)
    ).limit(50).all()
    
    # Check if can withdraw today
    can_withdraw = WalletService.can_withdraw_today(current_user.id)
    
    return render_template('wallet.html',
                         wallet=wallet,
                         transactions=transactions,
                         can_withdraw=can_withdraw)


@bp.route('/convert-to-airtime', methods=['GET', 'POST'])
@login_required
def convert_to_airtime():
    """Convert MIGP to airtime"""
    wallet = current_user.wallet
    
    if request.method == 'POST':
        try:
            # Get form data
            amount_rands = float(request.form.get('amount', 0))
            network = request.form.get('network', 'vodacom')
            
            # Validate amount
            min_amount = current_app.config['MIN_WITHDRAWAL_MIGP'] * current_app.config['MIGP_TO_RAND']
            max_amount = current_app.config['MAX_WITHDRAWAL_MIGP'] * current_app.config['MIGP_TO_RAND']
            
            if amount_rands < min_amount:
                flash(f'Minimum withdrawal is R{min_amount}', 'error')
                return redirect(url_for('wallet.convert_to_airtime'))
            
            if amount_rands > max_amount:
                flash(f'Maximum withdrawal is R{max_amount}', 'error')
                return redirect(url_for('wallet.convert_to_airtime'))
            
            # Calculate MIGP needed
            migp_needed = amount_rands / current_app.config['MIGP_TO_RAND']
            
            if wallet.balance < migp_needed:
                flash('Insufficient MIGP balance', 'error')
                return redirect(url_for('wallet.convert_to_airtime'))
            
            # Check daily limit
            if not WalletService.can_withdraw_today(current_user.id):
                flash('Daily withdrawal limit reached (3 per day)', 'error')
                return redirect(url_for('wallet.convert_to_airtime'))
            
            # Deduct MIGP and create pending transaction
            wallet, transaction = WalletService.deduct_migp(
                current_user.id,
                migp_needed,
                f'Airtime conversion: R{amount_rands} {network}'
            )
            
            # Update transaction with airtime details
            transaction.airtime_value = amount_rands
            transaction.airtime_network = network
            transaction.airtime_status = 'pending'
            db.session.commit()
            
            # Send airtime via Africa's Talking
            airtime_service = AirtimeService()
            success, reference, message = airtime_service.send_airtime(
                current_user.phone_number,
                amount_rands,
                transaction.id
            )
            
            if success:
                # Send SMS notification
                sms_service = SMSService()
                sms_message = f"Your R{amount_rands} {network.upper()} airtime has been sent!\n\nReference: {reference}\n\nMIG Points balance: {wallet.balance:.0f} MIGP (R{wallet.balance_in_rands:.2f})"
                sms_service.send_notification(current_user.phone_number, sms_message)
                
                flash(f'Success! R{amount_rands} airtime sent to your number!', 'success')
            else:
                # Refund MIGP on failure
                wallet.add_migp(migp_needed, f'Airtime refund: {message}')
                db.session.commit()
                
                flash(f'Airtime delivery failed: {message}. MIGP refunded.', 'error')
            
            return redirect(url_for('wallet.index'))
            
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            current_app.logger.error(f"Conversion error: {str(e)}")
            flash('An error occurred. Please try again.', 'error')
    
    # GET request - show form
    return render_template('convert_airtime.html', wallet=wallet)


@bp.route('/transaction/<int:transaction_id>')
@login_required
def transaction_detail(transaction_id):
    """View transaction details"""
    transaction = Transaction.query.get_or_404(transaction_id)
    
    # Ensure user owns this transaction
    if transaction.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('wallet.index'))
    
    return render_template('transaction_detail.html', transaction=transaction)


@bp.route('/api/balance')
@login_required
def api_balance():
    """API endpoint for current balance"""
    wallet = current_user.wallet
    return jsonify({
        'migp_balance': wallet.balance,
        'rand_balance': wallet.balance_in_rands,
        'lifetime_earned': wallet.lifetime_earned,
        'lifetime_spent': wallet.lifetime_spent
    })
