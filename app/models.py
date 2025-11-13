from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User account model"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(15), unique=True, nullable=False, index=True)
    phone_verified = db.Column(db.Boolean, default=False)
    otp_code = db.Column(db.String(6), nullable=True)
    otp_expiry = db.Column(db.DateTime, nullable=True)
    
    # Profile
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    
    # Premium status
    premium_tier = db.Column(db.String(20), default='free')  # free, premium, power_miner
    premium_expiry = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    wallet = db.relationship('Wallet', backref='user', uselist=False, lazy=True)
    transactions = db.relationship('Transaction', backref='user', lazy='dynamic')
    ad_views = db.relationship('AdView', backref='user', lazy='dynamic')
    
    def __repr__(self):
        return f'<User {self.phone_number}>'
    
    def generate_otp(self):
        """Generate 6-digit OTP"""
        import random
        self.otp_code = str(random.randint(100000, 999999))
        self.otp_expiry = datetime.utcnow() + timedelta(minutes=10)
        return self.otp_code
    
    def verify_otp(self, code):
        """Verify OTP code"""
        if not self.otp_code or not self.otp_expiry:
            return False
        if datetime.utcnow() > self.otp_expiry:
            return False
        if self.otp_code != code:
            return False
        self.phone_verified = True
        self.otp_code = None
        self.otp_expiry = None
        return True


class Wallet(db.Model):
    """User MIGP wallet"""
    __tablename__ = 'wallets'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    balance = db.Column(db.Float, default=0.0)  # MIGP balance (1 MIGP = R0.10)
    lifetime_earned = db.Column(db.Float, default=0.0)
    lifetime_spent = db.Column(db.Float, default=0.0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Wallet User:{self.user_id} Balance:{self.balance}>'
    
    def add_migp(self, amount, reason):
        """Add MIGP to wallet"""
        self.balance += amount
        self.lifetime_earned += amount
        self.updated_at = datetime.utcnow()
        
        # Create transaction record
        transaction = Transaction(
            user_id=self.user_id,
            type='earn',
            amount=amount,
            description=reason,
            balance_after=self.balance
        )
        db.session.add(transaction)
        return transaction
    
    def deduct_migp(self, amount, reason):
        """Deduct MIGP from wallet"""
        if self.balance < amount:
            raise ValueError("Insufficient balance")
        
        self.balance -= amount
        self.lifetime_spent += amount
        self.updated_at = datetime.utcnow()
        
        # Create transaction record
        transaction = Transaction(
            user_id=self.user_id,
            type='spend',
            amount=-amount,
            description=reason,
            balance_after=self.balance
        )
        db.session.add(transaction)
        return transaction
    
    @property
    def balance_in_rands(self):
        """Convert MIGP to Rands (1 MIGP = R0.10)"""
        return self.balance * 0.10


class Transaction(db.Model):
    """Transaction history"""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # earn, spend, bonus, referral
    amount = db.Column(db.Float, nullable=False)  # MIGP amount (positive or negative)
    description = db.Column(db.String(200))
    balance_after = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # For airtime redemptions
    airtime_value = db.Column(db.Float, nullable=True)  # Rand value
    airtime_network = db.Column(db.String(20), nullable=True)
    airtime_status = db.Column(db.String(20), default='pending')  # pending, completed, failed
    airtime_reference = db.Column(db.String(100), nullable=True)  # Africa's Talking ref
    
    def __repr__(self):
        return f'<Transaction {self.type} {self.amount} MIGP>'


class Ad(db.Model):
    """Advertisement campaigns"""
    __tablename__ = 'ads'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    advertiser = db.Column(db.String(100))
    
    # Ad content
    ad_type = db.Column(db.String(20), default='image')  # image, video, text
    image_url = db.Column(db.String(500))
    video_url = db.Column(db.String(500))
    click_url = db.Column(db.String(500))
    
    # Campaign details
    migp_reward = db.Column(db.Float, default=5.0)  # MIGP per view
    duration_seconds = db.Column(db.Integer, default=30)
    budget = db.Column(db.Float)  # Total budget
    spent = db.Column(db.Float, default=0.0)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    
    # Relationships
    views = db.relationship('AdView', backref='ad', lazy='dynamic')
    
    def __repr__(self):
        return f'<Ad {self.title}>'
    
    @property
    def views_count(self):
        return self.views.count()
    
    @property
    def completion_rate(self):
        total = self.views.count()
        if total == 0:
            return 0
        completed = self.views.filter_by(completed=True).count()
        return (completed / total) * 100


class AdView(db.Model):
    """Track ad views and completions"""
    __tablename__ = 'ad_views'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ad_id = db.Column(db.Integer, db.ForeignKey('ads.id'), nullable=False)
    
    viewed_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    completed = db.Column(db.Boolean, default=False)
    migp_earned = db.Column(db.Float, default=0.0)
    
    # Analytics
    watch_duration = db.Column(db.Integer)  # seconds
    device_type = db.Column(db.String(50))
    
    def __repr__(self):
        return f'<AdView User:{self.user_id} Ad:{self.ad_id}>'


class DailyStats(db.Model):
    """Daily aggregated statistics"""
    __tablename__ = 'daily_stats'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, unique=True, nullable=False, index=True)
    
    # User stats
    total_users = db.Column(db.Integer, default=0)
    active_users = db.Column(db.Integer, default=0)
    new_signups = db.Column(db.Integer, default=0)
    
    # Ad stats
    total_ad_views = db.Column(db.Integer, default=0)
    completed_ad_views = db.Column(db.Integer, default=0)
    
    # Financial stats
    migp_earned = db.Column(db.Float, default=0.0)
    migp_spent = db.Column(db.Float, default=0.0)
    airtime_redeemed = db.Column(db.Float, default=0.0)
    revenue = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<DailyStats {self.date}>'

