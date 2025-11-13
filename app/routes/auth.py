from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, current_user
from app.models import db, User, Wallet
from app.services.sms import SMSService
import phonenumbers
from datetime import datetime

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        phone_number = request.form.get('phone_number')
        
        # Validate phone number
        try:
            parsed = phonenumbers.parse(phone_number, "ZA")
            if not phonenumbers.is_valid_number(parsed):
                flash('Invalid phone number', 'error')
                return render_template('signup.html')
            
            # Format to E.164
            phone_number = phonenumbers.format_number(
                parsed, 
                phonenumbers.PhoneNumberFormat.E164
            )
        except:
            flash('Invalid phone number format. Use: 0821234567', 'error')
            return render_template('signup.html')
        
        # Check if user exists
        existing_user = User.query.filter_by(phone_number=phone_number).first()
        if existing_user:
            flash('Phone number already registered. Please login.', 'error')
            return redirect(url_for('auth.login'))
        
        # Create new user
        user = User(phone_number=phone_number)
        otp_code = user.generate_otp()
        
        db.session.add(user)
        db.session.commit()
        
        # Send OTP
        sms_service = SMSService()
        success, message = sms_service.send_otp(phone_number, otp_code)
        
        if success:
            flash('OTP sent to your phone!', 'success')
            return redirect(url_for('auth.verify_otp', user_id=user.id))
        else:
            flash(f'Failed to send OTP: {message}', 'error')
            db.session.delete(user)
            db.session.commit()
    
    return render_template('signup.html')


@bp.route('/verify-otp/<int:user_id>', methods=['GET', 'POST'])
def verify_otp(user_id):
    """Verify OTP code"""
    user = User.query.get_or_404(user_id)
    
    if user.phone_verified:
        flash('Phone already verified. Please login.', 'info')
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        otp_code = request.form.get('otp_code')
        
        if user.verify_otp(otp_code):
            # Create wallet for user
            wallet = Wallet(user_id=user.id, balance=10.0)  # Welcome bonus
            db.session.add(wallet)
            
            # Welcome bonus transaction
            from app.models import Transaction
            transaction = Transaction(
                user_id=user.id,
                type='bonus',
                amount=10.0,
                description='Welcome bonus',
                balance_after=10.0
            )
            db.session.add(transaction)
            
            db.session.commit()
            
            # Log user in
            login_user(user, remember=True)
            flash('Account verified! Welcome to MIG Points!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid or expired OTP', 'error')
    
    return render_template('verify_otp.html', user=user)


@bp.route('/resend-otp/<int:user_id>', methods=['POST'])
def resend_otp(user_id):
    """Resend OTP"""
    user = User.query.get_or_404(user_id)
    
    if user.phone_verified:
        return jsonify({'error': 'Phone already verified'}), 400
    
    otp_code = user.generate_otp()
    db.session.commit()
    
    sms_service = SMSService()
    success, message = sms_service.send_otp(user.phone_number, otp_code)
    
    if success:
        return jsonify({'message': 'OTP resent successfully'})
    else:
        return jsonify({'error': message}), 500


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        phone_number = request.form.get('phone_number')
        
        # Format phone number
        try:
            parsed = phonenumbers.parse(phone_number, "ZA")
            phone_number = phonenumbers.format_number(
                parsed, 
                phonenumbers.PhoneNumberFormat.E164
            )
        except:
            flash('Invalid phone number', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(phone_number=phone_number).first()
        
        if not user:
            flash('Phone number not registered', 'error')
            return render_template('login.html')
        
        if not user.phone_verified:
            flash('Please verify your phone first', 'warning')
            return redirect(url_for('auth.verify_otp', user_id=user.id))
        
        # Generate and send OTP for login
        otp_code = user.generate_otp()
        db.session.commit()
        
        sms_service = SMSService()
        success, message = sms_service.send_otp(phone_number, otp_code)
        
        if success:
            flash('OTP sent to your phone!', 'success')
            return redirect(url_for('auth.verify_login', user_id=user.id))
        else:
            flash(f'Failed to send OTP: {message}', 'error')
    
    return render_template('login.html')


@bp.route('/verify-login/<int:user_id>', methods=['GET', 'POST'])
def verify_login(user_id):
    """Verify login OTP"""
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        otp_code = request.form.get('otp_code')
        
        if user.verify_otp(otp_code):
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            login_user(user, remember=True)
            
            # Daily login bonus
            from datetime import date
            today = date.today()
            last_bonus = db.session.query(Transaction).filter(
                Transaction.user_id == user.id,
                Transaction.type == 'bonus',
                Transaction.description == 'Daily login bonus',
                db.func.date(Transaction.created_at) == today
            ).first()
            
            if not last_bonus:
                user.wallet.add_migp(
                    current_app.config['DAILY_LOGIN_BONUS'],
                    'Daily login bonus'
                )
                db.session.commit()
                flash(f"Welcome back! +{current_app.config['DAILY_LOGIN_BONUS']} MIGP bonus", 'success')
            
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.dashboard'))
        else:
            flash('Invalid or expired OTP', 'error')
    
    return render_template('verify_login.html', user=user)


@bp.route('/logout')
def logout():
    """User logout"""
    logout_user()
    flash('Logged out successfully', 'info')
    return redirect(url_for('main.index'))
