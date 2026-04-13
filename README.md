# Mood Tracker API

## Install
```
pip install -r requirements.txt
python seed.py
python app.py
```

## Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| POST | /auth/register | Create user |
| POST | /auth/login | Get token |
| GET | /mood-entries | List (paginated) |
| POST | /mood-entries | Create |
| GET | /mood-entries/<id> | Get one |
| PATCH | /mood-entries/<id> | Update |
| DELETE | /mood-entries/<id> | Delete |

## Test
```bash
# Register
curl -X POST http://localhost:5000/auth/register -H "Content-Type: application/json" -d '{"username":"john","email":"john@test.com","password":"pass123"}'

# Login
curl -X POST http://localhost:5000/auth/login -H "Content-Type: application/json" -d '{"username":"john","password":"pass123"}'

# Create entry (use token)
curl -X POST http://localhost:5000/mood-entries -H "Authorization: Bearer YOUR_TOKEN" -H "Content-Type: application/json" -d '{"mood_score":5,"note":"Great day!"}'
```

## Features
- JWT auth
- Users only see their own data
- Passwords hashed with bcrypt
- Pagination on list