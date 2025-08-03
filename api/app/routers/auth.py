"""
Authentication endpoints
"""
import json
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
    ResendVerificationRequest,
    VerificationStatusResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    OAuthInitiateResponse,
    OAuthCallbackRequest,
    AppleIDAuthRequest
)
from app.services.email import send_verification_email, send_password_reset_email
from app.services.email_service import EmailService
from app.services.email_verification import EmailVerificationService
from app.services.password_reset_service import PasswordResetService
from app.core.auth import get_current_user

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
    
    # Initialize email services
    email_service = EmailService(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_user=settings.smtp_user,
        smtp_password=settings.smtp_password,
        from_email=settings.smtp_from_address,
        from_name=settings.smtp_from_name,
        use_tls=settings.smtp_use_tls
    )
    verification_service = EmailVerificationService(email_service)
    
    # Send verification email
    await verification_service.send_verification_email(user, db)
    
    # Commit the transaction to save the verification token
    await db.commit()
    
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

@router.get("/oauth/google")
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
    
    # Redirect directly to Google
    return RedirectResponse(url=google_auth_url)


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
        
        # Log the Google user info for debugging
        logger.info("Google OAuth user info received", 
                   email=user_info.get("email"),
                   name=user_info.get("name"),
                   picture=user_info.get("picture"),
                   has_picture=bool(user_info.get("picture")))
    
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
            points_balance=settings.signup_bonus_credits,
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


@router.get("/oauth/facebook")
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
    
    # Redirect directly to Facebook
    return RedirectResponse(url=facebook_auth_url)


@router.post("/oauth/apple", response_model=AuthTokenResponse)
async def apple_oauth_authenticate(
    request: AppleIDAuthRequest,
    db: AsyncSession = Depends(get_db)
):
    """Authenticate with Apple ID token"""
    import jwt
    import requests
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.backends import default_backend
    
    try:
        # Decode the ID token without verification first to get the header
        unverified_header = jwt.get_unverified_header(request.id_token)
        
        # Get Apple's public keys
        apple_keys_response = requests.get("https://appleid.apple.com/auth/keys")
        apple_keys = apple_keys_response.json()
        
        # Find the key that matches the kid in the token header
        key_data = None
        for key in apple_keys['keys']:
            if key['kid'] == unverified_header['kid']:
                key_data = key
                break
        
        if not key_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token key"
            )
        
        # Decode and verify the token
        try:
            # Convert JWK to PEM for verification
            from jwt.algorithms import RSAAlgorithm
            public_key = RSAAlgorithm.from_jwk(json.dumps(key_data))
            
            # Verify and decode the token
            decoded_token = jwt.decode(
                request.id_token,
                public_key,
                algorithms=['RS256'],
                audience=settings.apple_client_id,
                issuer='https://appleid.apple.com'
            )
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid token: {str(e)}"
            )
        
        # Extract user info from token
        apple_user_id = decoded_token.get('sub')
        email = decoded_token.get('email')
        email_verified = decoded_token.get('email_verified', False)
        
        # Apple might not provide email in subsequent logins
        if not email and not apple_user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No user identifier provided"
            )
        
        # Find or create user
        stmt = select(User)
        if email:
            stmt = stmt.where(
                or_(
                    User.email == email,
                    and_(
                        User.auth_provider == AuthProvider.APPLE,
                        User.auth_provider_id == apple_user_id
                    )
                )
            )
        else:
            stmt = stmt.where(
                and_(
                    User.auth_provider == AuthProvider.APPLE,
                    User.auth_provider_id == apple_user_id
                )
            )
        
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            if not email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email required for new users"
                )
            
            # Create new user
            user = User(
                email=email,
                auth_provider=AuthProvider.APPLE,
                auth_provider_id=apple_user_id,
                email_verified=email_verified,
                points_balance=settings.signup_bonus_credits,
                status=UserStatus.ACTIVE,
                role="user"
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
        else:
            # Update last login
            user.last_login_at = datetime.utcnow()
            if email and not user.email:
                user.email = email
            await db.commit()
        
        # Create tokens
        tokens = create_user_tokens(user)
        
        # Convert user to response format
        user_dict = {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "avatar_url": user.avatar_url,
            "email_verified": user.email_verified,
            "auth_provider": user.auth_provider.value if hasattr(user.auth_provider, 'value') else user.auth_provider,
            "status": user.status.value if hasattr(user.status, 'value') else user.status,
            "role": user.role,
            "points_balance": user.points_balance,
            "created_at": user.created_at.isoformat(),
            "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None
        }
        
        return AuthTokenResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            token_type="bearer",
            expires_in=tokens["expires_in"],
            user=user_dict
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Apple OAuth error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication failed"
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
            points_balance=settings.signup_bonus_credits,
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




@router.post("/verify-email/{token}")
async def verify_email_with_token(
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """Verify email address with token"""
    # Initialize email services
    email_service = EmailService(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_user=settings.smtp_user,
        smtp_password=settings.smtp_password,
        from_email=settings.smtp_from_address,
        from_name=settings.smtp_from_name,
        use_tls=settings.smtp_use_tls
    )
    verification_service = EmailVerificationService(email_service)
    
    # Verify the token
    user = await verification_service.verify_token(token, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token"
        )
    
    # Create tokens for auto-login
    tokens = create_user_tokens(user)
    
    # Convert user to response format
    user_dict = {
        "id": str(user.id),
        "email": user.email,
        "email_verified": user.email_verified,
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
        "auth_provider": user.auth_provider.value if hasattr(user.auth_provider, 'value') else user.auth_provider,
        "status": user.status.value if hasattr(user.status, 'value') else user.status,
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


@router.post("/resend-verification")
async def resend_verification_email(
    request: ResendVerificationRequest,
    db: AsyncSession = Depends(get_db)
):
    """Resend verification email"""
    # Find user by email
    stmt = select(User).where(User.email == request.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        # Don't reveal if email exists
        return {"message": "If the email exists, a verification email has been sent", "next_allowed_at": None}
    
    if user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already verified"
        )
    
    # Initialize email services
    email_service = EmailService(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_user=settings.smtp_user,
        smtp_password=settings.smtp_password,
        from_email=settings.smtp_from_address,
        from_name=settings.smtp_from_name,
        use_tls=settings.smtp_use_tls
    )
    verification_service = EmailVerificationService(email_service)
    
    # Check rate limit
    can_resend, next_allowed = await verification_service.can_resend_email(request.email, db)
    
    if not can_resend:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many resend attempts. Please try again later.",
            headers={"X-Next-Allowed-At": next_allowed.isoformat() if next_allowed else ""}
        )
    
    # Record attempt and send email
    await verification_service.record_resend_attempt(request.email)
    success = await verification_service.send_verification_email(user, db)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification email. Please try again later."
        )
    
    return {"message": "Verification email sent", "next_allowed_at": None}


@router.get("/verification-status", response_model=VerificationStatusResponse)
async def check_verification_status(
    current_user: User = Depends(get_current_user)
):
    """Check email verification status of current user"""
    return VerificationStatusResponse(
        email_verified=current_user.email_verified,
        email=current_user.email
    )


@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    """Request password reset"""
    # Initialize services
    email_service = EmailService(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_user=settings.smtp_user,
        smtp_password=settings.smtp_password,
        from_email=settings.smtp_from_address,
        from_name=settings.smtp_from_name,
        use_tls=settings.smtp_use_tls
    )
    reset_service = PasswordResetService(email_service)
    
    # Check rate limiting
    can_request, next_allowed = await reset_service.can_request_reset(request.email)
    
    if not can_request:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many password reset requests. Please try again later.",
            headers={"X-Next-Allowed-At": next_allowed.isoformat() if next_allowed else ""}
        )
    
    # Record attempt
    await reset_service.record_reset_attempt(request.email)
    
    # Find user
    stmt = select(User).where(User.email == request.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user:
        # Only send email for users with email auth provider or users who have set a password
        if user.auth_provider == AuthProvider.EMAIL or user.password_hash:
            # Send password reset email
            await reset_service.send_reset_email(user, db)
        else:
            # OAuth-only users without password can't reset password
            logger.info("Password reset requested for OAuth-only user", 
                       email=request.email, 
                       auth_provider=user.auth_provider)
    
    # Always return success to prevent email enumeration
    return {"message": "If the email exists, a password reset link has been sent"}


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    """Reset password with token"""
    # Initialize services
    email_service = EmailService(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_user=settings.smtp_user,
        smtp_password=settings.smtp_password,
        from_email=settings.smtp_from_address,
        from_name=settings.smtp_from_name,
        use_tls=settings.smtp_use_tls
    )
    reset_service = PasswordResetService(email_service)
    
    # Validate password strength
    if len(request.new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    
    if not any(c in request.new_password for c in "!@#$%^&*(),.?\":{}|<>"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one special character"
        )
    
    # Reset password
    user = await reset_service.reset_password(request.token, request.new_password, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    # Create tokens for auto-login after password reset
    tokens = create_user_tokens(user)
    
    # Convert user to response format
    user_dict = {
        "id": str(user.id),
        "email": user.email,
        "email_verified": user.email_verified,
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
        "auth_provider": user.auth_provider.value if hasattr(user.auth_provider, 'value') else user.auth_provider,
        "status": user.status.value if hasattr(user.status, 'value') else user.status,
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