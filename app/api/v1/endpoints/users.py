from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from jose import jwt
from fastapi.security import OAuth2PasswordBearer
from app.api.deps import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserAdminResponse, UserUpdate
from app.core.config import settings
from app.services import user_service

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    return user


def require_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return user


# 👤 Normal users
@router.get("/users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()


# 🔐 Admin users (see hashed_password)
@router.get("/admin/users", response_model=list[UserAdminResponse])
def get_admin_users(
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):
    return db.query(User).all()

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Regular users can only update themselves
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this user")
    
    # Prevent regular users from changing role
    update_data = user_update.dict(exclude_unset=True)
    if current_user.role != "admin" and "role" in update_data:
        update_data.pop("role")

    updated_user = user_service.update_user(db, db_user, update_data)
    return updated_user

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Regular users can only delete themselves
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this user")
    
    user_service.delete_user(db, db_user)
    return None