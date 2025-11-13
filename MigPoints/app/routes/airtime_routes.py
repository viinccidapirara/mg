from flask import Blueprint, request, jsonify
from app.services.airtime import AirtimeService

airtime_bp = Blueprint('airtime', __name__)
airtime_service = AirtimeService()

@airtime_bp.route('/send_airtime', methods=['POST'])
def send_airtime():
    data = request.get_json()
    phone_number = data.get('phone_number')
    amount = data.get('amount')
    transaction_id = data.get('transaction_id')

    if not phone_number or not amount:
        return jsonify({'error': 'Phone number and amount are required'}), 400

    success, reference, message = airtime_service.send_airtime(phone_number, amount, transaction_id)
    return jsonify({'success': success, 'reference': reference, 'message': message})

@airtime_bp.route('/check_balance', methods=['GET'])
def check_balance():
    balance = airtime_service.check_balance()
    return jsonify({'balance': balance})