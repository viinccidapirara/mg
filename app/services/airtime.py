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
