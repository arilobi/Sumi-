from flask import Blueprint, request, jsonify
from models import Book, db
from flask_jwt_extended import jwt_required, get_jwt
from functools import wraps

admin_bp = Blueprint('admin_bp', __name__)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if claims.get('role') != 'admin':
            return jsonify({'message': 'Admins only!'}), 403
        return fn(*args, **kwargs)
    return wrapper

@admin_bp.route('/books', methods=['POST'])
@jwt_required()
@admin_required
def add_book():
    data = request.get_json()
    title = data.get('title')
    author = data.get('author')
    overall_rating = data.get('overall_rating', 0)

    new_book = Book(title=title, author=author, overall_rating=overall_rating)
    db.session.add(new_book)
    db.session.commit()

    return jsonify({'message': 'Book added successfully'}), 201
