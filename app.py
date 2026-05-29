import os
from flask import Flask
from flask_jwt_extended import JWTManager
from database import init_db
from auth import auth
from categories import categories
from transactions import transactions

app = Flask(__name__)

app.config['JWT_SECRET_KEY'] = os.environ.get(
    'JWT_SECRET_KEY',
    'finance-secret-key-change-in-production'
)

jwt = JWTManager(app)

app.register_blueprint(auth)
app.register_blueprint(categories)
app.register_blueprint(transactions)

init_db()                  # ✅ HERE — outside everything

@app.route('/')
def health_check():
    return {"status": "Finance Tracker API is running!"}, 200

if __name__ == '__main__':
    app.run(debug=False)   # ✅ No init_db() here anymore