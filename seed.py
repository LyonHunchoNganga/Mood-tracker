from app import db, User, Mood, app
from flask_bcrypt import Bcrypt
import random

bcrypt = Bcrypt(app)

with app.app_context():
    db.drop_all(); db.create_all()

    u = User(username="john",
             password=bcrypt.generate_password_hash("123").decode())
    db.session.add(u); db.session.commit()

    for i in range(3):
        db.session.add(Mood(
            mood=random.choice(["happy","sad","ok"]),
            note="test",
            user_id=u.id
        ))

    db.session.commit()
    print("seed done")