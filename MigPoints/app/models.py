from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Transaction(db.Model):
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(15), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    airtime_status = db.Column(db.String(20), nullable=False)
    airtime_reference = db.Column(db.String(50), nullable=True)

    def __repr__(self):
        return f'<Transaction {self.id}: {self.phone_number} - {self.amount} - {self.airtime_status}>'