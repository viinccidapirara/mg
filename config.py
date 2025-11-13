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