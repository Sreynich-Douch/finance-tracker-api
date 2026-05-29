import os
from flask import Flask
from flask_jwt_extended import JWTManager
from database import init_db
from auth import auth
from categories import categories
from transactions import transactions

app = Flask(__name__)

# In production, secret key comes from environment variable
app.config['JWT_SECRET_KEY'] = os.environ.get(
    'JWT_SECRET_KEY',
    'finance-secret-key-change-in-production'
)

jwt = JWTManager(app)

app.register_blueprint(auth)
app.register_blueprint(categories)
app.register_blueprint(transactions)


if __name__ == '__main__':
    init_db()
    app.run(debug=False)        # debug=False in production!