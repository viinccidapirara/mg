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
