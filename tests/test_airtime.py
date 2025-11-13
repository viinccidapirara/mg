import unittest
from unittest.mock import patch, MagicMock
from app.services.airtime import AirtimeService

class TestAirtimeService(unittest.TestCase):
    @patch('app.services.airtime.africastalking')
    def test_send_airtime_success(self, mock_africastalking):
        mock_airtime = MagicMock()
        mock_airtime.send.return_value = {
            'responses': [{'status': 'Sent', 'requestId': '12345'}]
        }
        mock_africastalking.Airtime = mock_airtime
        service = AirtimeService()
        success, reference, message = service.send_airtime('+27123456789', 10)
        self.assertTrue(success)
        self.assertEqual(reference, '12345')
        self.assertEqual(message, 'Airtime sent successfully')

    @patch('app.services.airtime.africastalking')
    def test_send_airtime_failure(self, mock_africastalking):
        mock_airtime = MagicMock()
        mock_airtime.send.return_value = {
            'responses': [{'status': 'Failed', 'errorMessage': 'Insufficient balance'}]
        }
        mock_africastalking.Airtime = mock_airtime
        service = AirtimeService()
        success, reference, message = service.send_airtime('+27123456789', 10)
        self.assertFalse(success)
        self.assertIsNone(reference)
        self.assertEqual(message, 'Insufficient balance')

    @patch('app.services.airtime.africastalking')
    def test_check_balance(self, mock_africastalking):
        mock_app = MagicMock()
        mock_app.fetch_application_data.return_value = {
            'UserData': {'balance': 'ZAR 100.00'}
        }
        mock_africastalking.Application = mock_app
        service = AirtimeService()
        balance = service.check_balance()
        self.assertEqual(balance, 'ZAR 100.00')

if __name__ == '__main__':
    unittest.main()
