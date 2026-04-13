# Mood Tracker API

A simple Flask API for tracking mood entries with JWT authentication.

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Seed the database
python seed.py

# Run the app
python app.py
```

The API runs at http://localhost:5000

## Endpoints

### Auth
- POST /auth/register - Create new user
- POST /auth/login - Login to get token

### Mood Entries (require JWT)
- GET /mood-entries - List entries (paginated)
- POST /mood-entries - Create entry
- GET /mood-entries/<id> - Get single entry
- PATCH /mood-entries/<id> - Update entry
- DELETE /mood-entries/<id> - Delete entry

## Testing with cURL

Register:
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "email": "john@test.com", "password": "pass123"}'
```

Login:
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "password": "pass123"}'
```

Create mood entry (replace TOKEN with your access token):
```bash
curl -X POST http://localhost:5000/mood-entries \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{"mood_score": 5, "note": "Feeling great!"}'
```

Get entries:
```bash
curl -X GET http://localhost:5000/mood-entries \
  -H "Authorization: Bearer TOKEN"
```

## Features
- JWT authentication
- Password hashing with bcrypt
- Users can only see/edit their own entries
- Pagination on listing