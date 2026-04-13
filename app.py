import os
import re
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///mood.db')
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'dev-jwt-secret')

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def set_password(self, pwd):
        self.password_hash = bcrypt.generate_password_hash(pwd).decode('utf-8')

    def check_password(self, pwd):
        return bcrypt.check_password_hash(self.password_hash, pwd)

    def to_dict(self):
        return {'id': self.id, 'username': self.username, 'email': self.email}


class MoodEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mood_score = db.Column(db.Integer, nullable=False)
    note = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def to_dict(self):
        return {'id': self.id, 'mood_score': self.mood_score, 'note': self.note, 'user_id': self.user_id}



EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

@app.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'error': 'Missing fields'}), 400

    if not EMAIL_REGEX.match(email):
        return jsonify({'error': 'Invalid email format'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username taken'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 400

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'User created', 'user': user.to_dict()}), 201


@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid credentials'}), 401

    token = create_access_token(identity=user.id)
    return jsonify({'token': token, 'user': user.to_dict()}), 200


@app.route('/mood-entries', methods=['GET'])
@jwt_required()
def get_entries():
    user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    entries = MoodEntry.query.filter_by(user_id=user_id).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'mood_entries': [e.to_dict() for e in entries.items],
        'total': entries.total,
        'page': entries.page,
        'pages': entries.pages
    }), 200


@app.route('/mood-entries', methods=['POST'])
@jwt_required()
def create_entry():
    user_id = get_jwt_identity()
    data = request.get_json()
    score = data.get('mood_score')
    note = data.get('note')

    if not score or score < 1 or score > 5:
        return jsonify({'error': 'mood_score must be 1-5'}), 400

    entry = MoodEntry(mood_score=score, note=note, user_id=user_id)
    db.session.add(entry)
    db.session.commit()

    return jsonify({'message': 'Created', 'entry': entry.to_dict()}), 201


@app.route('/mood-entries/<int:id>', methods=['GET'])
@jwt_required()
def get_entry(id):
    user_id = get_jwt_identity()
    entry = MoodEntry.query.filter_by(id=id, user_id=user_id).first()
    if not entry:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(entry.to_dict()), 200


@app.route('/mood-entries/<int:id>', methods=['PATCH'])
@jwt_required()
def update_entry(id):
    user_id = get_jwt_identity()
    entry = MoodEntry.query.filter_by(id=id, user_id=user_id).first()
    if not entry:
        return jsonify({'error': 'Not found'}), 404
    
    data = request.get_json()
    if 'mood_score' in data:
        score = data['mood_score']
        if score < 1 or score > 5:
            return jsonify({'error': 'mood_score must be 1-5'}), 400
        entry.mood_score = score
    if 'note' in data:
        entry.note = data['note']
    
    db.session.commit()
    return jsonify({'message': 'Updated', 'entry': entry.to_dict()}), 200


@app.route('/mood-entries/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_entry(id):
    user_id = get_jwt_identity()
    entry = MoodEntry.query.filter_by(id=id, user_id=user_id).first()
    if not entry:
        return jsonify({'error': 'Not found'}), 404
    db.session.delete(entry)
    db.session.commit()
    return jsonify({'message': 'Deleted'}), 200


@app.route('/', methods=['GET'])
def index():
    return jsonify({'message': 'Mood Tracker API'})



with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)