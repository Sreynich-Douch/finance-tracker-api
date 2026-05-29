from flask import Blueprint, request, jsonify
from database import get_connection
from flask_jwt_extended import create_access_token
import bcrypt

auth = Blueprint('auth', __name__)


@auth.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or 'username' not in data or 'password' not in data:
        return jsonify({"error": "Username and password required"}), 400

    username = data['username']
    password = data['password']
    hashed   = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    if cursor.fetchone():
        conn.close()
        return jsonify({"error": "Username already taken"}), 400

    cursor.execute(
        'INSERT INTO users (username, password) VALUES (?, ?)',
        (username, hashed)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": f"Welcome {username}! Account created!"}), 201


@auth.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or 'username' not in data or 'password' not in data:
        return jsonify({"error": "Username and password required"}), 400

    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users WHERE username = ?', (data['username'],))
    user = cursor.fetchone()
    conn.close()

    if user is None or not bcrypt.checkpw(
        data['password'].encode('utf-8'), user['password']
    ):
        return jsonify({"error": "Invalid username or password"}), 401

    token = create_access_token(identity=str(user['id']))
    return jsonify({
        "message": f"Welcome back {data['username']}!",
        "token":   token
    }), 200