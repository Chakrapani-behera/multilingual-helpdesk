
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import User

from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserProfileUpdate,
    UserResponse
)

from app.services.auth_service import (
    get_current_user,
    get_admin_user,
    hash_password
)


router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)


# -------------------------------------------------
# ADMIN: CREATE AGENT
# -------------------------------------------------

@router.post("/", response_model=UserResponse, status_code=201)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    existing_user = db.query(User).filter(
        User.email == data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    if data.role != "agent":
        raise HTTPException(
            status_code=400,
            detail="Only agent accounts can be created through this endpoint"
        )

    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        role="agent"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


# -------------------------------------------------
# ADMIN: GET ALL USERS
# -------------------------------------------------

@router.get("/", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    return db.query(User).order_by(User.id).all()


# -------------------------------------------------
# ADMIN AND AGENT: GET OWN PROFILE
# -------------------------------------------------

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# -------------------------------------------------
# ADMIN AND AGENT: UPDATE OWN PROFILE
# -------------------------------------------------

@router.put("/me", response_model=UserResponse)
def update_my_profile(
    data: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update"
        )

    if "email" in updates:
        existing_user = db.query(User).filter(
            User.email == updates["email"],
            User.id != current_user.id
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

    for field, value in updates.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user


# -------------------------------------------------
# ADMIN: GET PARTICULAR USER
# -------------------------------------------------

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


# -------------------------------------------------
# ADMIN: UPDATE AGENT DETAILS
# -------------------------------------------------

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.role != "agent":
        raise HTTPException(
            status_code=400,
            detail="Only agent accounts can be updated"
        )

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update"
        )

    if "email" in updates:
        existing_user = db.query(User).filter(
            User.email == updates["email"],
            User.id != user_id
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

    for field, value in updates.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user
