from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_connection

categories = Blueprint('categories', __name__)


# GET — all my categories
@categories.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    user_id = get_jwt_identity()
    conn    = get_connection()
    cursor  = conn.cursor()

    cursor.execute(
        'SELECT * FROM categories WHERE user_id = ?', (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    return jsonify([dict(row) for row in rows]), 200


# POST — create a category
@categories.route('/categories', methods=['POST'])
@jwt_required()
def create_category():
    user_id = get_jwt_identity()
    data    = request.get_json()

    if not data or 'name' not in data:
        return jsonify({"error": "Category name is required"}), 400

    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        'INSERT INTO categories (name, user_id) VALUES (?, ?)',
        (data['name'], user_id)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id":      new_id,
        "name":    data['name'],
        "user_id": user_id
    }), 201


# DELETE — remove a category
@categories.route('/categories/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_category(id):
    user_id = get_jwt_identity()
    conn    = get_connection()
    cursor  = conn.cursor()

    cursor.execute(
        'SELECT * FROM categories WHERE id = ? AND user_id = ?',
        (id, user_id)
    )
    if cursor.fetchone() is None:
        conn.close()
        return jsonify({"error": "Category not found"}), 404

    cursor.execute('DELETE FROM categories WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Category deleted"}), 200