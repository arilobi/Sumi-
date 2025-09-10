from flask import Blueprint, request, jsonify
from models import db, Book, Shelf, Review, User
from flask_jwt_extended import jwt_required, get_jwt_identity

client_bp = Blueprint('client_bp', __name__)

@client_bp.route('/books', methods=['GET'])
@jwt_required()
def get_books():
    books = Book.query.all()
    return jsonify([{'id': book.id, 'title': book.title, 'author': book.author, 'overall_rating': book.overall_rating} for book in books])

@client_bp.route('/shelf', methods=['POST'])
@jwt_required()
def add_to_shelf():
    data = request.get_json()
    book_id = data.get('book_id')
    status = data.get('status')
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    new_shelf_item = Shelf(user_id=user.id, book_id=book_id, status=status)
    db.session.add(new_shelf_item)
    db.session.commit()

    return jsonify({'message': 'Book added to shelf'}), 201

@client_bp.route('/shelf', methods=['GET'])
@jwt_required()
def get_shelf():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    shelves = Shelf.query.filter_by(user_id=user.id).all()

    return jsonify([{'book': shelf.book.title, 'status': shelf.status} for shelf in shelves])

@client_bp.route('/reviews', methods=['POST'])
@jwt_required()
def add_review():
    data = request.get_json()
    book_id = data.get('book_id')
    rating = data.get('rating')
    review_text = data.get('review_text')
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    new_review = Review(user_id=user.id, book_id=book_id, rating=rating, review_text=review_text)
    db.session.add(new_review)
    db.session.commit()

    return jsonify({'message': 'Review added'}), 201

@client_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    data = request.get_json()
    username = data.get('username')
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if username:
        user.username = username
        db.session.commit()
        return jsonify({'message': 'Profile updated successfully'}), 200

    return jsonify({'message': 'No changes provided'}), 400
