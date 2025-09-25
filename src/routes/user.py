from flask import Blueprint, jsonify, request, current_app
from src.models.user import User, db
from sqlalchemy.exc import SQLAlchemyError

user_bp = Blueprint('user', __name__)

@user_bp.route('/users', methods=['GET'])
def get_users():
    try:
        users = User.query.all()
        return jsonify([user.to_dict() for user in users])
    except SQLAlchemyError as e:
        current_app.logger.error(f"DB Error on getting users: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'データベースエラーが発生しました'
        }), 500

@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.json
    if not data or not 'username' in data or not 'email' in data:
        return jsonify({'success': False, 'message': 'Invalid input'}), 400
    
    try:
        user = User(username=data['username'], email=data['email'])
        db.session.add(user)
        db.session.commit()
        return jsonify(user.to_dict()), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on user creation: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'データベースエラーが発生しました'
        }), 500

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        return jsonify(user.to_dict())
    except SQLAlchemyError as e:
        current_app.logger.error(f"DB Error on getting user {user_id}: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'データベースエラーが発生しました'
        }), 500

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.json
    if not data:
        return jsonify({'success': False, 'message': 'Invalid input'}), 400

    try:
        user = User.query.get_or_404(user_id)
        user.username = data.get('username', user.username)
        user.email = data.get('email', user.email)
        db.session.commit()
        return jsonify(user.to_dict())
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on user update {user_id}: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'データベースエラーが発生しました'
        }), 500

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return '', 204
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"DB Error on user deletion {user_id}: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'データベースエラーが発生しました'
        }), 500