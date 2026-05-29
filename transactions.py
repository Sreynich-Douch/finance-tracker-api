from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_connection

transactions = Blueprint('transactions', __name__)


# GET — all my transactions
@transactions.route('/transactions', methods=['GET'])
@jwt_required()
def get_transactions():
    user_id = get_jwt_identity()
    conn    = get_connection()
    cursor  = conn.cursor()

    cursor.execute('''
        SELECT t.id, t.type, t.amount, t.description,
               t.created_at, c.name as category
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
        ORDER BY t.created_at DESC
    ''', (user_id,))

    rows = cursor.fetchall()
    conn.close()

    return jsonify([dict(row) for row in rows]), 200


# GET — my balance summary
@transactions.route('/transactions/summary', methods=['GET'])
@jwt_required()
def get_summary():
    user_id = get_jwt_identity()
    conn    = get_connection()
    cursor  = conn.cursor()

    # Total income
    cursor.execute('''
        SELECT COALESCE(SUM(amount), 0) as total
        FROM transactions
        WHERE user_id = ? AND type = 'income'
    ''', (user_id,))
    income = cursor.fetchone()['total']

    # Total expenses
    cursor.execute('''
        SELECT COALESCE(SUM(amount), 0) as total
        FROM transactions
        WHERE user_id = ? AND type = 'expense'
    ''', (user_id,))
    expenses = cursor.fetchone()['total']
    conn.close()

    return jsonify({
        "total_income":   income,
        "total_expenses": expenses,
        "balance":        income - expenses
    }), 200


# POST — add a transaction
@transactions.route('/transactions', methods=['POST'])
@jwt_required()
def create_transaction():
    user_id = get_jwt_identity()
    data    = request.get_json()

    # Validate required fields
    if not data or 'type' not in data or 'amount' not in data:
        return jsonify({"error": "Type and amount are required"}), 400

    if data['type'] not in ['income', 'expense']:
        return jsonify({"error": "Type must be 'income' or 'expense'"}), 400

    if data['amount'] <= 0:
        return jsonify({"error": "Amount must be greater than 0"}), 400

    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO transactions
            (type, amount, description, category_id, user_id)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        data['type'],
        data['amount'],
        data.get('description', ''),
        data.get('category_id', None),
        user_id
    ))

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id":          new_id,
        "type":        data['type'],
        "amount":      data['amount'],
        "description": data.get('description', ''),
        "user_id":     user_id
    }), 201


# DELETE — remove a transaction
@transactions.route('/transactions/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_transaction(id):
    user_id = get_jwt_identity()
    conn    = get_connection()
    cursor  = conn.cursor()

    cursor.execute(
        'SELECT * FROM transactions WHERE id = ? AND user_id = ?',
        (id, user_id)
    )
    if cursor.fetchone() is None:
        conn.close()
        return jsonify({"error": "Transaction not found"}), 404

    cursor.execute('DELETE FROM transactions WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Transaction deleted"}), 200