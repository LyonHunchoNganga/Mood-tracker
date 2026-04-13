from faker import Faker
from app import app, db
from models import User, MoodEntry
import random

fake = Faker()


def seed():
    """Seed the database with sample data"""
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if we already have users
        if User.query.count() > 0:
            print("Database already has users, skipping seed")
            return
        
        # Create 5 users
        users = []
        for i in range(5):
            user = User(
                username=fake.unique.user_name(),
                email=fake.unique.email()
            )
            user.set_password('password123')
            users.append(user)
        
        db.session.add_all(users)
        db.session.commit()
        
        # Create random mood entries for each user
        for user in users:
            for _ in range(random.randint(3, 8)):
                entry = MoodEntry(
                    mood_score=random.randint(1, 5),
                    note=fake.sentence() if random.random() > 0.3 else None,
                    user_id=user.id
                )
                db.session.add(entry)
        
        db.session.commit()
        print(f"Created {len(users)} users with mood entries")


if __name__ == '__main__':
    seed()