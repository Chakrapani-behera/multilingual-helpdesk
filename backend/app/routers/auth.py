
from datetime import datetime, timezone
import logging

from app.rate_limiter import limiter
import jwt
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    Request,
    status,
    
)
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.config import COOKIE_SECURE
from app.database.connection import get_db
from app.database.models import User, RefreshToken
from app.schemas.auth import UserResponse

from app.services.auth_service import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str
):
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="none" if COOKIE_SECURE else "lax",
        max_age=TOKEN_EXPIRE_MINUTES * 60,
        path="/"
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="none" if COOKIE_SECURE else "lax",
        max_age=REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path="/api/auth"
    )


@router.post("/login", response_model=UserResponse)
@limiter.limit("5/minute")
def login(
    request: Request,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if not user:
        logger.warning("Failed login attempt: user not found")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    if not user.is_active:
        logger.warning("Inactive account login attempt: user_id=%s", user.id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    if not verify_password(form_data.password, user.password_hash):
        logger.warning("Failed login attempt: invalid password for user_id=%s", user.id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    access_token = create_access_token(user.id)

    refresh_token, token_id, expires_at = (
        create_refresh_token(user.id)
    )

    try:
        refresh_session = RefreshToken(
            token_id=token_id,
            user_id=user.id,
            expires_at=expires_at
        )

        db.add(refresh_session)
        db.commit()

    except Exception:
        db.rollback()
        logger.exception("Failed to create login session for user_id=%s", user.id)
        raise HTTPException(
            status_code=500,
            detail="Could not create login session"
        )

    set_auth_cookies(
        response,
        access_token,
        refresh_token
    )

    logger.info("User logged in: user_id=%s role=%s", user.id, user.role)
    return user


@router.post("/refresh")
@limiter.limit("5/minute")
def refresh_access_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("refresh_token")

    if not token:
        logger.warning("Token refresh failed: missing refresh token")
        raise HTTPException(
            status_code=401,
            detail="Refresh token missing. Please login again."
        )

    try:
        payload = decode_token(token, "refresh")

        user_id = int(payload.get("sub"))
        token_id = payload.get("jti")

        if not token_id:
            raise ValueError("Missing token ID")

    except (jwt.InvalidTokenError, TypeError, ValueError):
        logger.warning("Token refresh failed: invalid or expired refresh token")
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token. Please login again."
        )

    session = db.query(RefreshToken).filter(
        RefreshToken.token_id == token_id,
        RefreshToken.user_id == user_id
    ).first()

    if not session or session.is_revoked:
        logger.warning("Token refresh failed: token revoked or session missing for user_id=%s", user_id)
        raise HTTPException(
            status_code=401,
            detail="Refresh token has already been used or revoked."
        )

    expiry = session.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= datetime.now(timezone.utc):
        session.is_revoked = True
        db.commit()

        logger.warning("Token refresh failed: session expired for user_id=%s", user_id)
        raise HTTPException(
            status_code=401,
            detail="Refresh token expired. Please login again."
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user or not user.is_active:
        logger.warning("Token refresh failed: user_id=%s inactive or missing", user_id)
        raise HTTPException(
            status_code=401,
            detail="User is inactive or does not exist."
        )

    new_access_token = create_access_token(user.id)

    new_refresh_token, new_token_id, new_expiry = (
        create_refresh_token(user.id)
    )

    try:
        # Invalidate the old refresh token
        session.is_revoked = True

        # Store the replacement refresh token
        new_session = RefreshToken(
            token_id=new_token_id,
            user_id=user.id,
            expires_at=new_expiry
        )

        db.add(new_session)
        db.commit()

    except Exception:
        db.rollback()
        logger.exception("Failed to refresh authentication session for user_id=%s", user.id)
        raise HTTPException(
            status_code=500,
            detail="Could not refresh authentication session"
        )

    set_auth_cookies(
        response,
        new_access_token,
        new_refresh_token
    )

    logger.info("Access token refreshed for user_id=%s", user.id)
    return {
        "message": "Tokens refreshed successfully"
    }


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("refresh_token")

    if token:
        try:
            payload = decode_token(token, "refresh")
            token_id = payload.get("jti")

            session = db.query(RefreshToken).filter(
                RefreshToken.token_id == token_id
            ).first()

            if session and not session.is_revoked:
                session.is_revoked = True
                db.commit()

            logger.info("User logged out: user_id=%s", payload.get("sub"))

        except jwt.InvalidTokenError:
            db.rollback()
            logger.warning("Logout requested with invalid refresh token")
    else:
        logger.info("Logout completed without refresh token")

    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="none" if COOKIE_SECURE else "lax",
        path="/"
    )

    response.delete_cookie(
        key="refresh_token",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="none" if COOKIE_SECURE else "lax",
        path="/api/auth"
    )

    return {
        "message": "Logged out successfully"
    }


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user
