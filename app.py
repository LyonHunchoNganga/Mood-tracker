from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from config import SECRET_KEY, SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS, JWT_SECRET_KEY
from models import db, User, MoodEntry
from datetime import datetime

# Create the Flask app
app = Flask(__name__)

# Configure the app
app.config['SECRET_KEY'] = SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS
app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY

# Initialize extensions
db.init_app(app)
jwt = JWTManager(app)


# ==================== AUTH ROUTES ====================

@app.route('/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    # Check all fields are provided
    if not username or not email or not password:
        return jsonify({'error': 'Please provide username, email and password'}), 400
    
    # Check if user already exists
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already taken'}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already taken'}), 400
    
    # Create new user
    user = User(username=username, email=email)
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': 'User created successfully',
        'user': user.to_dict()
    }), 201


@app.route('/auth/login', methods=['POST'])
def login():
    """Login and get JWT token"""
    data = request.get_json()
    
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Please provide username and password'}), 400
    
    # Find user and check password
    user = User.query.filter_by(username=username).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid username or password'}), 401
    
    # Create access token
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'access_token': access_token,
        'user': user.to_dict()
    }), 200


# ==================== MOOD ENTRY ROUTES ====================

@app.route('/mood-entries', methods=['GET'])
@jwt_required()
def get_mood_entries():
    """Get all mood entries for the current user (paginated)"""
    current_user_id = get_jwt_identity()
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Query mood entries for this user only
    entries = MoodEntry.query.filter_by(user_id=current_user_id)\
        .order_by(MoodEntry.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'mood_entries': [entry.to_dict() for entry in entries.items],
        'total': entries.total,
        'page': entries.page,
        'pages': entries.pages
    }), 200


@app.route('/mood-entries', methods=['POST'])
@jwt_required()
def create_mood_entry():
    """Create a new mood entry"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    mood_score = data.get('mood_score')
    note = data.get('note')
    
    if mood_score is None:
        return jsonify({'error': 'Please provide mood_score'}), 400
    
    # Validate mood score is between 1 and 5
    if mood_score < 1 or mood_score > 5:
        return jsonify({'error': 'mood_score must be between 1 and 5'}), 400
    
    # Create the entry
    entry = MoodEntry(
        mood_score=mood_score,
        note=note,
        user_id=current_user_id
    )
    
    db.session.add(entry)
    db.session.commit()
    
    return jsonify({
        'message': 'Mood entry created',
        'mood_entry': entry.to_dict()
    }), 201


@app.route('/mood-entries/<int:entry_id>', methods=['GET'])
@jwt_required()
def get_mood_entry(entry_id):
    """Get a specific mood entry"""
    current_user_id = get_jwt_identity()
    
    # Find entry that belongs to current user
    entry = MoodEntry.query.filter_by(id=entry_id, user_id=current_user_id).first()
    
    if not entry:
        return jsonify({'error': 'Mood entry not found'}), 404
    
    return jsonify({'mood_entry': entry.to_dict()}), 200


@app.route('/mood-entries/<int:entry_id>', methods=['PATCH'])
@jwt_required()
def update_mood_entry(entry_id):
    """Update a mood entry"""
    current_user_id = get_jwt_identity()
    
    # Find entry that belongs to current user
    entry = MoodEntry.query.filter_by(id=entry_id, user_id=current_user_id).first()
    
    if not entry:
        return jsonify({'error': 'Mood entry not found'}), 404
    
    data = request.get_json()
    
    if 'mood_score' in data:
        mood_score = data['mood_score']
        if mood_score < 1 or mood_score > 5:
            return jsonify({'error': 'mood_score must be between 1 and 5'}), 400
        entry.mood_score = mood_score
    
    if 'note' in data:
        entry.note = data['note']
    
    entry.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Mood entry updated',
        'mood_entry': entry.to_dict()
    }), 200


@app.route('/mood-entries/<int:entry_id>', methods=['DELETE'])
@jwt_required()
def delete_mood_entry(entry_id):
    """Delete a mood entry"""
    current_user_id = get_jwt_identity()
    
    # Find entry that belongs to current user
    entry = MoodEntry.query.filter_by(id=entry_id, user_id=current_user_id).first()
    
    if not entry:
        return jsonify({'error': 'Mood entry not found'}), 404
    
    db.session.delete(entry)
    db.session.commit()
    
    return jsonify({'message': 'Mood entry deleted'}), 200


# ==================== HOME ROUTE ====================

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({'message': 'Mood Tracker API', 'version': '1.0'})


# Create the database tables
with app.app_context():
    db.create_all()


# Run the app
if __name__ == '__main__':
    app.run(debug=True)