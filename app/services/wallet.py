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
