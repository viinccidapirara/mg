# MigPoints Project

MigPoints is a Flask application for sending airtime using Africa's Talking API. It supports user management, wallet, ads, and more.

## Features
- Send airtime to phone numbers
- Check Africa's Talking account balance
- User authentication and wallet management
- Ad viewing and rewards

## Setup
1. Clone the repository
2. Create and activate a Python virtual environment
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Set environment variables for Africa's Talking credentials and Flask secret key
5. Run database migrations:
   ```powershell
   flask db upgrade
   ```
6. Start the app:
   ```powershell
   flask run
   ```

## Testing
Run unit tests:
```powershell
python -m unittest discover tests
```

## Project Structure
See the workspace tree for details.
