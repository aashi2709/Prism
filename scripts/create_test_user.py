from app.db.database import SessionLocal
from app.models.user import User


with SessionLocal() as session:
    user = User(name="Test Student")
    session.add(user)
    session.commit()

    print(f"Test user created: {user.id}")
