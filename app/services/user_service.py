from sqlalchemy.orm import Session
from app.repositories import user_repository
from app.core.security import hash_password, verify_password

def register_user(db: Session, user):
    existing = user_repository.get_by_email(db, user.email)
    if existing:
        raise Exception("Email already exists")

    return user_repository.create(db, {
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "hashed_password": hash_password(user.password)
    })

def authenticate(db: Session, email: str, password: str):
    user = user_repository.get_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

def update_user(db: Session, db_user, update_data: dict):
    # Handle password separately
    if "password" in update_data:
        update_data["hashed_password"] = hash_password(update_data.pop("password"))

    return user_repository.update(db, db_user, update_data)

def delete_user(db: Session, db_user):
    return user_repository.delete(db, db_user)