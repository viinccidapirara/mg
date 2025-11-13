# MigPoints Project

## Overview
MigPoints is a Flask application that integrates with Africa's Talking API to facilitate airtime transactions. The application allows users to send airtime to phone numbers and check their account balance.

## Project Structure
```
MigPoints
├── app
│   ├── __init__.py
│   ├── models.py
│   ├── services
│   │   ├── __init__.py
│   │   └── airtime.py
│   ├── routes
│   │   ├── __init__.py
│   │   └── airtime_routes.py
│   └── config.py
├── requirements.txt
├── README.md
```

## Installation
1. Clone the repository:
   ```
   git clone <repository-url>
   cd MigPoints
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   ```

3. Activate the virtual environment:
   - On Windows:
     ```
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```
     source venv/bin/activate
     ```

4. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Configuration
Before running the application, configure the necessary environment variables in `app/config.py`:
- `AT_USERNAME`: Your Africa's Talking username.
- `AT_API_KEY`: Your Africa's Talking API key.

## Usage
To run the application, use the following command:
```
flask run
```

## API Endpoints
- **Send Airtime**
  - Endpoint: `/send_airtime`
  - Method: `POST`
  - Description: Sends airtime to a specified phone number.

- **Check Balance**
  - Endpoint: `/check_balance`
  - Method: `GET`
  - Description: Retrieves the account balance from Africa's Talking.

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.