from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///mood.db"

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True)
    password = db.Column(db.String(200))

class Mood(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mood = db.Column(db.String(50))
    note = db.Column(db.String(200))
    user_id = db.Column(db.Integer)

@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    u = User(username=data["username"],
             password=bcrypt.generate_password_hash(data["password"]).decode())
    db.session.add(u); db.session.commit()
    return {"msg": "created"}

@app.route("/login", methods=["POST"])
def login():
    d = request.json
    u = User.query.filter_by(username=d["username"]).first()
    if u and bcrypt.check_password_hash(u.password, d["password"]):
        return {"user_id": u.id}
    return {"error": "bad login"}

@app.route("/moods", methods=["POST"])
def add():
    d = request.json
    m = Mood(mood=d["mood"], note=d.get("note"), user_id=d["user_id"])
    db.session.add(m); db.session.commit()
    return {"msg": "added"}

@app.route("/moods", methods=["GET"])
def get():
    return jsonify([{"mood": m.mood, "note": m.note} for m in Mood.query.all()])

@app.route("/moods/<int:id>", methods=["DELETE"])
def delete(id):
    m = Mood.query.get(id)
    db.session.delete(m); db.session.commit()
    return {"msg": "deleted"}

with app.app_context():
    db.create_all()

app.run(debug=True)