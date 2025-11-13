# MIG Points Platform - Complete Implementation Guide
## Flask + Africa's Talking + Pocket Router Setup

---

## 📋 Table of Contents
1. [Overview](#overview)
2. [What You Have vs What You Need](#what-you-have)
3. [System Architecture](#architecture)
4. [Router Configuration](#router-setup)
5. [Development Environment Setup](#dev-setup)
6. [Database Design](#database)
7. [Flask Application Structure](#flask-structure)
8. [Captive Portal Implementation](#captive-portal)
9. [User Authentication System](#authentication)
10. [MIGP Wallet System](#wallet)
11. [Ad Serving System](#ads)
12. [Africa's Talking Integration](#africas-talking)
13. [Mining System (Optional)](#mining)
14. [Testing Guide](#testing)
15. [Deployment Checklist](#deployment)
16. [Troubleshooting](#troubleshooting)

---

## 🎯 Overview {#overview}

**What We're Building:**
A Flask web application that runs on your laptop, connects to your pocket router, and provides:
- Captive portal for WiFi access
- User registration via phone number (Africa's Talking SMS)
- Ad viewing to earn MIGP tokens
- Airtime redemption (Africa's Talking Airtime API)
- Admin dashboard

**Technology Stack:**
- **Backend:** Python 3.8+ with Flask
- **Database:** SQLite (for testing) → PostgreSQL (for production)
- **Frontend:** HTML5, CSS3, JavaScript (no React needed)
- **SMS/Airtime:** Africa's Talking API
- **Router:** Your pocket router with captive portal

---

## 🔧 What You Have vs What You Need {#what-you-have}

### What You Already Have ✅
- Pocket router (running webserver web1.1)
- Laptop for development
- Internet connection

### What You Need to Get 🛒

**Software (Free):**
- Python 3.8+ ([python.org](https://python.org))
- Git ([git-scm.com](https://git-scm.com))
- Visual Studio Code or any text editor
- Postman (for API testing)

**Accounts (Free Tier Available):**
- Africa's Talking account ([africastalking.com](https://africastalking.com))
  - Get API key and username
  - Load R20-50 for testing SMS/airtime
- GitHub account (for code backup)

**Hardware (Optional for Production):**
- Better router with captive portal support (MikroTik ~R600)
- Raspberry Pi 4 for deployment (~R1,200)

---

## 🏗️ System Architecture {#architecture}

```
┌─────────────────────────────────────────────────────────┐
│                    USER'S PHONE                         │
│  1. Connects to WiFi                                    │
│  2. Redirected to Captive Portal (Flask App)           │
│  3. Signs up with phone number                          │
│  4. Receives OTP via SMS (Africa's Talking)            │
│  5. Watches ads, earns MIGP                             │
│  6. Converts MIGP → Airtime (Africa's Talking)         │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│                  POCKET ROUTER                          │
│  - Provides WiFi network                                │
│  - Redirects HTTP requests to Flask app                │
│  - DNS hijacking for captive portal                     │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│              YOUR LAPTOP (Flask Server)                 │
│  ┌─────────────────────────────────────────┐           │
│  │  Flask Application (Port 5000)          │           │
│  │  - User Authentication                   │           │
│  │  - Wallet Management                     │           │
│  │  - Ad Serving                            │           │
│  │  - Airtime Redemption                    │           │
│  └─────────────────────────────────────────┘           │
│              ↓                    ↓                     │
│  ┌──────────────────┐  ┌──────────────────┐           │
│  │  SQLite Database │  │  Africa's Talking│           │
│  │  - Users         │  │  API Client      │           │
│  │  - Transactions  │  │  - Send SMS      │           │
│  │  - MIGP Balances │  │  - Send Airtime  │           │
│  └──────────────────┘  └──────────────────┘           │
└─────────────────────────────────────────────────────────┘
```

---

## 📡 Router Configuration {#router-setup}

### Step 1: Access Your Router

1. **Connect to your router's WiFi**
2. **Open browser and go to:** `http://192.168.1.1` or `http://192.168.0.1`
   - Common router IPs: `192.168.1.1`, `192.168.0.1`, `10.0.0.1`
   - Check router label for default IP
3. **Login:**
   - Default username: `admin`
   - Default password: `admin` or `password` (check router label)

### Step 2: Enable Captive Portal

Since your router has web1.1, it likely supports basic HTTP redirection:

**Option A: DNS Hijacking (Easiest)**
```
1. Go to: Advanced Settings → DNS Settings
2. Set Primary DNS to your laptop's IP (e.g., 192.168.1.100)
3. Enable "DNS Proxy" or "DNS Forwarding"
4. This will redirect all DNS requests to your Flask app
```

**Option B: HTTP Redirect (Better)**
```
1. Go to: Firewall → NAT → Port Forwarding
2. Add rule:
   - Service: HTTP
   - External Port: 80
   - Internal IP: [Your Laptop IP]
   - Internal Port: 5000
   - Protocol: TCP
3. Enable "Captive Portal" if option exists
```

### Step 3: Configure DHCP

```
1. Go to: Network → DHCP Settings
2. Configure:
   - DHCP Range: 192.168.1.100 - 192.168.1.200
   - Lease Time: 24 hours
   - Gateway: 192.168.1.1 (router IP)
   - DNS: 192.168.1.100 (your laptop IP)
```

### Step 4: Set Static IP for Your Laptop

**On Windows:**
```
1. Control Panel → Network and Sharing
2. Change adapter settings
3. Right-click WiFi → Properties
4. IPv4 → Properties
5. Use following IP:
   - IP: 192.168.1.100
   - Subnet: 255.255.255.0
   - Gateway: 192.168.1.1
   - DNS: 8.8.8.8
```

**On Linux/Mac:**
```bash
# Edit network settings in System Settings
# Or use command line:
sudo ifconfig [interface] 192.168.1.100 netmask 255.255.255.0
sudo route add default gw 192.168.1.1
```

### Step 5: Test Redirection

```bash
# From another device connected to router WiFi:
# Try to visit any website, should redirect to your laptop:5000
http://google.com → http://192.168.1.100:5000
```

---

## 💻 Development Environment Setup {#dev-setup}

### Step 1: Install Python

**Windows:**
```bash
# Download from python.org
# During install, check "Add Python to PATH"

# Verify installation:
python --version  # Should show Python 3.8+
pip --version
```

**Linux:**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

**Mac:**
```bash
brew install python3
```

### Step 2: Create Project Directory

```bash
mkdir mig_points_platform
cd mig_points_platform

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

### Step 3: Install Required Packages

Create `requirements.txt`:
```txt
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-WTF==1.2.1
Flask-Migrate==4.0.5
africastalking==1.2.7
requests==2.31.0
python-dotenv==1.0.0
gunicorn==21.2.0
phonenumbers==8.13.25
Werkzeug==3.0.1
```

Install packages:
```bash
pip install -r requirements.txt
```

### Step 4: Project Structure

Create this folder structure:
```
mig_points_platform/
├── venv/                    # Virtual environment (ignored in git)
├── app/
│   ├── __init__.py         # Flask app factory
│   ├── models.py           # Database models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py         # Login, signup, OTP
│   │   ├── main.py         # Home, dashboard
│   │   ├── ads.py          # Ad serving
│   │   ├── wallet.py       # MIGP wallet, airtime redemption
│   │   └── admin.py        # Admin dashboard
│   ├── templates/          # HTML files
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── signup.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── watch_ad.html
│   │   └── wallet.html
│   ├── static/             # CSS, JS, images
│   │   ├── css/
│   │   │   └── style.css
│   │   ├── js/
│   │   │   └── main.js
│   │   └── ads/            # Ad creative files
│   ├── services/
│   │   ├── __init__.py
│   │   ├── sms.py          # Africa's Talking SMS
│   │   ├── airtime.py      # Africa's Talking Airtime
│   │   └── wallet.py       # MIGP logic
│   └── utils/
│       ├── __init__.py
│       └── decorators.py   # Custom decorators
├── migrations/              # Database migrations
├── tests/                   # Test files
├── config.py               # Configuration
├── run.py                  # Application entry point
├── .env                    # Environment variables (SECRET!)
├── .gitignore
├── requirements.txt
└── README.md
```

Create this structure:
```bash
mkdir -p app/{routes,templates,static/{css,js,ads},services,utils} tests migrations
touch app/__init__.py app/models.py config.py run.py .env .gitignore
touch app/routes/{__init__.py,auth.py,main.py,ads.py,wallet.py,admin.py}
touch app/services/{__init__.py,sms.py,airtime.py,wallet.py}
touch app/utils/{__init__.py,decorators.py}
```

---

## 🗄️ Database Design {#database}

### SQLite Schema (Development)

**`app/models.py`:**
```python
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
```

---

## 🔨 Flask Application Structure {#flask-structure}

### Configuration (`config.py`)

```python
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///migpoints.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Africa's Talking
    AT_USERNAME = os.environ.get('AT_USERNAME')  # Get from africastalking.com
    AT_API_KEY = os.environ.get('AT_API_KEY')
    AT_SENDER_ID = os.environ.get('AT_SENDER_ID', 'MIGPoints')
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = False  # Set True in production with HTTPS
    
    # MIGP Economics
    MIGP_TO_RAND = 0.10  # 1 MIGP = R0.10
    AD_VIEW_REWARD = 5.0  # MIGP per ad view
    DAILY_LOGIN_BONUS = 10.0  # MIGP
    REFERRAL_BONUS = 200.0  # MIGP
    
    # Limits
    MIN_WITHDRAWAL_MIGP = 100.0  # R10
    MAX_WITHDRAWAL_MIGP = 1000.0  # R100
    MAX_DAILY_WITHDRAWALS = 3
    
    # Rate Limiting
    RATELIMIT_STORAGE_URL = "memory://"


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
```

### Environment Variables (`.env`)

```bash
# KEEP THIS FILE SECRET - ADD TO .gitignore

# Flask
SECRET_KEY=your-super-secret-key-here-change-this
FLASK_ENV=development

# Africa's Talking (Get from africastalking.com)
AT_USERNAME=sandbox  # Change to your username after testing
AT_API_KEY=your_api_key_here
AT_SENDER_ID=MIGPoints

# Database (for production)
# DATABASE_URL=postgresql://user:pass@localhost/migpoints

# Server
HOST=0.0.0.0
PORT=5000
```

### Application Factory (`app/__init__.py`)

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    # Configure login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    # User loader for Flask-Login
    from app.models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register blueprints
    from app.routes import auth, main, ads, wallet, admin
    
    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(ads.bp)
    app.register_blueprint(wallet.bp)
    app.register_blueprint(admin.bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app
```

### Application Entry Point (`run.py`)

```python
import os
from app import create_app

app = create_app(os.getenv('FLASK_ENV') or 'development')

if __name__ == '__main__':
    app.run(
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', 5000)),
        debug=True
    )
```

---

## 🔐 Captive Portal Implementation {#captive-portal}

### Main Routes (`app/routes/main.py`)

```python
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
```

---

## 🔑 User Authentication System {#authentication}

### Africa's Talking SMS Service (`app/services/sms.py`)

```python
import africastalking
from flask import current_app

class SMSService:
    """Africa's Talking SMS integration"""
    
    def __init__(self):
        username = current_app.config['AT_USERNAME']
        api_key = current_app.config['AT_API_KEY']
        
        # Initialize SDK
        africastalking.initialize(username, api_key)
        self.sms = africastalking.SMS
    
    def send_otp(self, phone_number, otp_code):
        """Send OTP via SMS"""
        try:
            message = f"Your MIG Points verification code is: {otp_code}\n\nValid for 10 minutes.\n\nDo not share this code."
            
            response = self.sms.send(
                message=message,
                recipients=[phone_number],
                sender_id=current_app.config.get('AT_SENDER_ID')
            )
            
            # Check response
            if response['SMSMessageData']['Recipients']:
                recipient = response['SMSMessageData']['Recipients'][0]
                if recipient['status'] == 'Success':
                    return True, "OTP sent successfully"
                else:
                    return False, f"Failed: {recipient['status']}"
            
            return False, "No recipients"
            
        except Exception as e:
            current_app.logger.error(f"SMS Error: {str(e)}")
            return False, str(e)
    
    def send_notification(self, phone_number, message):
        """Send general notification SMS"""
        try:
            response = self.sms.send(
                message=message,
                recipients=[phone_number],
                sender_id=current_app.config.get('AT_SENDER_ID')
            )
            return True
        except Exception as e:
            current_app.logger.error(f"Notification Error: {str(e)}")
            return False
```

### Authentication Routes (`app/routes/auth.py`)

```python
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
```

---

## 💰 MIGP Wallet System {#wallet}

### Wallet Service (`app/services/wallet.py`)

```python
from app.models import db, Wallet, Transaction
from flask import current_app
from datetime import datetime, date

class WalletService:
    """MIGP wallet management"""
    
    @staticmethod
    def get_user_wallet(user_id):
        """Get or create wallet for user"""
        wallet = Wallet.query.filter_by(user_id=user_id).first()
        if not wallet:
            wallet = Wallet(user_id=user_id)
            db.session.add(wallet)
            db.session.commit()
        return wallet
    
    @staticmethod
    def add_migp(user_id, amount, reason):
        """Add MIGP to user wallet"""
        wallet = WalletService.get_user_wallet(user_id)
        transaction = wallet.add_migp(amount, reason)
        db.session.commit()
        return wallet, transaction
    
    @staticmethod
    def deduct_migp(user_id, amount, reason):
        """Deduct MIGP from user wallet"""
        wallet = WalletService.get_user_wallet(user_id)
        
        if wallet.balance < amount:
            raise ValueError("Insufficient balance")
        
        transaction = wallet.deduct_migp(amount, reason)
        db.session.commit()
        return wallet, transaction
    
    @staticmethod
    def can_withdraw_today(user_id):
        """Check if user can withdraw today"""
        today = date.today()
        withdrawals_today = Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.type == 'spend',
            db.func.date(Transaction.created_at) == today,
            Transaction.airtime_value.isnot(None)
        ).count()
        
        max_withdrawals = current_app.config['MAX_DAILY_WITHDRAWALS']
        return withdrawals_today < max_withdrawals
    
    @staticmethod
    def get_balance_in_rands(user_id):
        """Get wallet balance in Rands"""
        wallet = WalletService.get_user_wallet(user_id)
        return wallet.balance * current_app.config['MIGP_TO_RAND']
```

### Africa's Talking Airtime Service (`app/services/airtime.py`)

```python
import africastalking
from flask import current_app
from app.models import db, Transaction

class AirtimeService:
    """Africa's Talking Airtime integration"""
    
    def __init__(self):
        username = current_app.config['AT_USERNAME']
        api_key = current_app.config['AT_API_KEY']
        
        africastalking.initialize(username, api_key)
        self.airtime = africastalking.Airtime
    
    def send_airtime(self, phone_number, amount, transaction_id=None):
        """
        Send airtime to phone number
        
        Args:
            phone_number: Recipient phone (E.164 format)
            amount: Amount in ZAR (e.g., 10 for R10)
            transaction_id: Optional transaction ID for tracking
        
        Returns:
            (success: bool, reference: str, message: str)
        """
        try:
            # Africa's Talking expects amount as string with currency
            # Format: "ZAR 10" for R10
            amount_str = f"ZAR {amount}"
            
            recipients = [{
                "phoneNumber": phone_number,
                "currencyCode": "ZAR",
                "amount": amount
            }]
            
            response = self.airtime.send(recipients=recipients)
            
            # Parse response
            if response['responses']:
                result = response['responses'][0]
                
                if result['status'] == 'Sent':
                    # Update transaction if provided
                    if transaction_id:
                        transaction = Transaction.query.get(transaction_id)
                        if transaction:
                            transaction.airtime_status = 'completed'
                            transaction.airtime_reference = result.get('requestId')
                            db.session.commit()
                    
                    return True, result.get('requestId'), 'Airtime sent successfully'
                else:
                    error_msg = result.get('errorMessage', 'Unknown error')
                    
                    # Update transaction as failed
                    if transaction_id:
                        transaction = Transaction.query.get(transaction_id)
                        if transaction:
                            transaction.airtime_status = 'failed'
                            db.session.commit()
                    
                    return False, None, error_msg
            
            return False, None, 'No response from service'
            
        except Exception as e:
            current_app.logger.error(f"Airtime Error: {str(e)}")
            
            # Update transaction as failed
            if transaction_id:
                transaction = Transaction.query.get(transaction_id)
                if transaction:
                    transaction.airtime_status = 'failed'
                    db.session.commit()
            
            return False, None, str(e)
    
    def check_balance(self):
        """Check Africa's Talking account balance"""
        try:
            app = africastalking.Application
            balance = app.fetch_application_data()
            return balance.get('UserData', {}).get('balance', 'Unknown')
        except Exception as e:
            current_app.logger.error(f"Balance check error: {str(e)}")
            return None
```

### Wallet Routes (`app/routes/wallet.py`)

```python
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
```

---

## 📺 Ad Serving System {#ads}

### Ad Routes (`app/routes/ads.py`)

```python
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
```

---

## 👨‍💼 Admin Dashboard {#admin}

### Admin Routes (`app/routes/admin.py`)

```python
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
```

---

## 🧪 Testing Guide {#testing}

### Manual Testing Checklist

```markdown
## Pre-Deployment Testing

### 1. Router Setup
- [ ] Can access router admin panel
- [ ] Static IP set on laptop (192.168.1.100)
- [ ] DNS forwarding configured
- [ ] Can connect to router WiFi from phone
- [ ] HTTP requests redirect to laptop:5000

### 2. Flask Application
- [ ] App starts without errors: `python run.py`
- [ ] Can access http://192.168.1.100:5000 from laptop
- [ ] Can access from phone connected to router WiFi
- [ ] Database created (migpoints.db file exists)

### 3. User Registration
- [ ] Can access signup page
- [ ] Phone number validation works
- [ ] OTP sent via Africa's Talking
- [ ] OTP verification works
- [ ] User created in database
- [ ] Wallet created with welcome bonus
- [ ] Can login with phone number

### 4. Ad Viewing
- [ ] Can see available ads
- [ ] Can click to watch ad
- [ ] Ad displays correctly
- [ ] Timer counts down
- [ ] MIGP awarded on completion
- [ ] Balance updates correctly
- [ ] Can't watch same ad twice in 24h

### 5. Airtime Conversion
- [ ] Can access wallet page
- [ ] Balance displays correctly
- [ ] Conversion form works
- [ ] Validation prevents invalid amounts
- [ ] MIGP deducted correctly
- [ ] Airtime sent via Africa's Talking
- [ ] SMS confirmation received
- [ ] Transaction