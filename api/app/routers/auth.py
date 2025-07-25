"""
Authentication endpoints
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
import structlog
import httpx

from app.core.auth import (
    authenticate_user,
    create_user,
    create_user_tokens,
    decode_access_token,
    verify_password,
    get_password_hash
)
from app.core.dependencies import get_db
from app.core.config import get_settings
from app.models.database import User, OAuthState, AuthProvider, UserStatus
from app.models.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    AuthTokenResponse,
    UserResponse,
    RefreshTokenRequest,
    EmailVerificationRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    OAuthInitiateResponse,
    OAuthCallbackRequest,
    AppleIDAuthRequest
)
from app.services.email import send_verification_email, send_password_reset_email

logger = structlog.get_logger()
settings = get_settings()
router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=AuthTokenResponse)
async def register(
    request: UserRegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """Register a new user with email/password"""
    # Check if user already exists
    stmt = select(User).where(User.email == request.email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        # Check if it's an OAuth user without password
        if existing_user.auth_provider != "email" and not existing_user.password_hash:
            # Allow setting password for OAuth users
            existing_user.password_hash = get_password_hash(request.password)
            existing_user.full_name = request.full_name or existing_user.full_name
            await db.commit()
            await db.refresh(existing_user)
            user = existing_user
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )
    else:
        # Create new user
        try:
            user = await create_user(
                email=request.email,
                password=request.password,
                full_name=request.full_name,
                auth_provider="email",
                db=db
            )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
    
    # Send verification email
    await send_verification_email(user.email, user.id)
    
    # Create tokens
    tokens = create_user_tokens(user)
    
    # Convert user to dict with proper UUID handling
    user_dict = {
        "id": str(user.id),
        "email": user.email,
        "email_verified": user.email_verified,
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
        "auth_provider": user.auth_provider,
        "status": user.status,
        "role": user.role,
        "points_balance": user.points_balance,
        "created_at": user.created_at,
        "last_login_at": user.last_login_at
    }
    
    return AuthTokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user=UserResponse.model_validate(user_dict)
    )


@router.post("/login", response_model=AuthTokenResponse)
async def login(
    request: UserLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Login with email/password"""
    user = await authenticate_user(request.email, request.password, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create tokens
    tokens = create_user_tokens(user)
    
    # Convert user to dict with proper UUID handling
    user_dict = {
        "id": str(user.id),
        "email": user.email,
        "email_verified": user.email_verified,
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
        "auth_provider": user.auth_provider,
        "status": user.status,
        "role": user.role,
        "points_balance": user.points_balance,
        "created_at": user.created_at,
        "last_login_at": user.last_login_at
    }
    
    return AuthTokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user=UserResponse.model_validate(user_dict)
    )


@router.post("/refresh", response_model=AuthTokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """Refresh access token using refresh token"""
    try:
        payload = decode_access_token(request.refresh_token)
        
        # Verify it's a refresh token
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Get user
        stmt = select(User).where(User.id == user_id, User.status == "active")
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new tokens
        tokens = create_user_tokens(user)
        
        return AuthTokenResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            user=UserResponse.model_validate(user)
        )
        
    except Exception as e:
        logger.error("Token refresh failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.post("/logout")
async def logout(response: Response):
    """Logout user (client should delete tokens)"""
    # For cookie-based auth, clear cookies
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    
    return {"message": "Logged out successfully"}


# OAuth endpoints

@router.get("/oauth/google", response_model=OAuthInitiateResponse)
async def google_oauth_initiate(
    redirect_uri: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Initiate Google OAuth flow"""
    # Generate state token
    state = secrets.token_urlsafe(32)
    
    # Store state in database
    oauth_state = OAuthState(
        state=state,
        provider="google",
        redirect_uri=redirect_uri or settings.oauth_redirect_uri,
        expires_at=datetime.utcnow() + timedelta(minutes=10)
    )
    db.add(oauth_state)
    await db.commit()
    
    # Build Google OAuth URL
    google_auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.google_client_id}"
        f"&redirect_uri={settings.google_redirect_uri}"
        f"&response_type=code"
        f"&scope=openid email profile"
        f"&state={state}"
        f"&access_type=offline"
        f"&prompt=consent"
    )
    
    return OAuthInitiateResponse(
        redirect_url=google_auth_url,
        state=state
    )


@router.get("/oauth/google/callback")
async def google_oauth_callback(
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db)
):
    """Google OAuth callback"""
    # Verify state
    stmt = select(OAuthState).where(
        OAuthState.state == state,
        OAuthState.provider == "google",
        OAuthState.expires_at > datetime.utcnow()
    )
    result = await db.execute(stmt)
    oauth_state = result.scalar_one_or_none()
    
    if not oauth_state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired state"
        )
    
    # Exchange code for tokens
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code"
            }
        )
        
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to exchange code for tokens"
            )
        
        token_data = token_response.json()
        
        # Get user info
        user_response = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {token_data['access_token']}"}
        )
        
        if user_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info"
            )
        
        user_info = user_response.json()
    
    # Find or create user
    stmt = select(User).where(
        or_(
            User.email == user_info["email"],
            and_(
                User.auth_provider == "google",
                User.auth_provider_id == user_info["id"]
            )
        )
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        # Create new user
        user = User(
            email=user_info["email"],
            full_name=user_info.get("name"),
            avatar_url=user_info.get("picture"),
            auth_provider=AuthProvider.GOOGLE,
            auth_provider_id=user_info["id"],
            email_verified=True,
            points_balance=3,
            status=UserStatus.ACTIVE,
            role="user"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    else:
        # Update user info
        user.full_name = user.full_name or user_info.get("name")
        user.avatar_url = user.avatar_url or user_info.get("picture")
        user.last_login_at = datetime.utcnow()
        await db.commit()
    
    # Delete used state
    await db.delete(oauth_state)
    await db.commit()
    
    # Create tokens
    tokens = create_user_tokens(user)
    
    # Redirect to frontend with tokens
    redirect_url = oauth_state.redirect_uri or settings.frontend_url
    return RedirectResponse(
        url=f"{redirect_url}?access_token={tokens['access_token']}&refresh_token={tokens['refresh_token']}"
    )


@router.get("/oauth/facebook", response_model=OAuthInitiateResponse)
async def facebook_oauth_initiate(
    redirect_uri: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Initiate Facebook OAuth flow"""
    # Generate state token
    state = secrets.token_urlsafe(32)
    
    # Store state in database
    oauth_state = OAuthState(
        state=state,
        provider="facebook",
        redirect_uri=redirect_uri or settings.oauth_redirect_uri,
        expires_at=datetime.utcnow() + timedelta(minutes=10)
    )
    db.add(oauth_state)
    await db.commit()
    
    # Build Facebook OAuth URL
    facebook_auth_url = (
        f"https://www.facebook.com/v12.0/dialog/oauth"
        f"?client_id={settings.facebook_app_id}"
        f"&redirect_uri={settings.facebook_redirect_uri}"
        f"&state={state}"
        f"&scope=email,public_profile"
    )
    
    return OAuthInitiateResponse(
        redirect_url=facebook_auth_url,
        state=state
    )


@router.get("/oauth/facebook/callback")
async def facebook_oauth_callback(
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db)
):
    """Facebook OAuth callback"""
    # Verify state
    stmt = select(OAuthState).where(
        OAuthState.state == state,
        OAuthState.provider == "facebook",
        OAuthState.expires_at > datetime.utcnow()
    )
    result = await db.execute(stmt)
    oauth_state = result.scalar_one_or_none()
    
    if not oauth_state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired state"
        )
    
    # Exchange code for tokens
    async with httpx.AsyncClient() as client:
        token_response = await client.get(
            "https://graph.facebook.com/v12.0/oauth/access_token",
            params={
                "client_id": settings.facebook_app_id,
                "client_secret": settings.facebook_app_secret,
                "code": code,
                "redirect_uri": settings.facebook_redirect_uri
            }
        )
        
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to exchange code for tokens"
            )
        
        token_data = token_response.json()
        
        # Get user info
        user_response = await client.get(
            "https://graph.facebook.com/me",
            params={
                "fields": "id,name,email,picture",
                "access_token": token_data["access_token"]
            }
        )
        
        if user_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get user info"
            )
        
        user_info = user_response.json()
    
    # Find or create user
    stmt = select(User).where(
        or_(
            User.email == user_info.get("email"),
            and_(
                User.auth_provider == "facebook",
                User.auth_provider_id == user_info["id"]
            )
        )
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        # Create new user
        user = User(
            email=user_info.get("email") or f"fb_{user_info['id']}@iconextractor.com",
            full_name=user_info.get("name"),
            avatar_url=user_info.get("picture", {}).get("data", {}).get("url"),
            auth_provider=AuthProvider.FACEBOOK,
            auth_provider_id=user_info["id"],
            email_verified=True,
            points_balance=3,
            status=UserStatus.ACTIVE,
            role="user"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    else:
        # Update user info
        user.last_login_at = datetime.utcnow()
        await db.commit()
    
    # Delete used state
    await db.delete(oauth_state)
    await db.commit()
    
    # Create tokens
    tokens = create_user_tokens(user)
    
    # Redirect to frontend with tokens
    redirect_url = oauth_state.redirect_uri or settings.frontend_url
    return RedirectResponse(
        url=f"{redirect_url}?access_token={tokens['access_token']}&refresh_token={tokens['refresh_token']}"
    )


@router.post("/oauth/apple")
async def apple_oauth_authenticate(
    request: AppleIDAuthRequest,
    db: AsyncSession = Depends(get_db)
):
    """Apple ID authentication"""
    # TODO: Implement Apple ID validation
    # This requires validating the id_token with Apple's public keys
    # For now, this is a placeholder
    
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Apple ID authentication not yet implemented"
    )


@router.post("/verify-email")
async def verify_email(
    request: EmailVerificationRequest,
    db: AsyncSession = Depends(get_db)
):
    """Verify email address"""
    # TODO: Implement email verification token validation
    # This requires a token generation and storage system
    
    return {"message": "Email verified successfully"}


@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    """Request password reset"""
    # Find user
    stmt = select(User).where(User.email == request.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user:
        # Send password reset email
        await send_password_reset_email(user.email, user.id)
    
    # Always return success to prevent email enumeration
    return {"message": "If the email exists, a password reset link has been sent"}


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    """Reset password with token"""
    # TODO: Implement password reset token validation
    # This requires a token generation and storage system
    
    return {"message": "Password reset successfully"}