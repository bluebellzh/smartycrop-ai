# Email Validation Implementation Plan

## Overview
Implement a complete email validation system for SmartyCrop that requires users to verify their email before accessing the platform. Users receive 10 free points upon successful email verification.

## Flow Diagram
```
User Signs Up → Account Created (inactive) → Redirect to Email Verification Page → 
Verification Email Sent → User Clicks Link → Account Activated → 
10 Free Points Awarded → Auto-Redirect to Dashboard
```

## 1. Database Schema Updates

### New Table: email_verification_tokens
```sql
CREATE TABLE email_verification_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) NOT NULL UNIQUE,
    expires_at TIMESTAMP NOT NULL,
    used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_token (token),
    INDEX idx_expires (expires_at)
);
```

## 2. Frontend Implementation

### A. Email Verification Pending Page
**Path**: `smartcrop-web/src/components/auth/EmailVerificationPending.tsx`

**Features**:
- Clean, centered design matching existing auth pages
- Display user's email address
- "Resend Email" button with 60-second cooldown
- Auto-check verification status every 5 seconds
- **Auto-redirect to dashboard when verified**
- Loading states and toast notifications
- Responsive design

**Key Behaviors**:
- Polls `/api/v1/auth/verification-status` every 5 seconds
- When verified, shows success message then redirects to `/dashboard`
- Prevents navigation away while unverified
- Shows countdown timer on resend button

### B. Update Existing Auth Components

**LoginPage.tsx**:
- Check `email_verified` in response
- Redirect to `/verify-email-pending` if false
- Store email in session storage for display

**RegisterPage.tsx**:
- After successful registration, check `email_verified`
- Redirect to `/verify-email-pending` instead of dashboard
- Pass email through navigation state

## 3. Backend Implementation

### A. New API Endpoints

```python
# api/app/routers/auth.py

@router.post("/verify-email/{token}")
async def verify_email_with_token(token: str, db: AsyncSession):
    """
    - Validate token exists and not expired
    - Mark user.email_verified = True
    - Award 10 signup bonus points
    - Create points transaction record
    - Mark token as used
    - Return success response
    """

@router.post("/resend-verification")
async def resend_verification_email(request: ResendVerificationRequest, db: AsyncSession):
    """
    - Rate limit check (1 per minute per email)
    - Find user by email
    - Generate new verification token
    - Send verification email
    - Return success with next_allowed_at timestamp
    """

@router.get("/verification-status")
async def check_verification_status(current_user: User = Depends(get_current_user)):
    """
    - Return {email_verified: bool, email: str}
    - Used for polling from verification pending page
    """
```

### B. Email Verification Service
**Path**: `api/app/services/email_verification.py`

```python
class EmailVerificationService:
    async def create_verification_token(user_id: UUID, db: AsyncSession) -> str
    async def verify_token(token: str, db: AsyncSession) -> User
    async def cleanup_expired_tokens(db: AsyncSession) -> int
    async def can_resend_email(email: str, db: AsyncSession) -> tuple[bool, datetime]
```

### C. Update Email Service
**Path**: `api/app/services/email_service.py`

Add new method:
```python
async def send_verification_email(self, to_email: str, user_name: str, verification_url: str, db: AsyncSession) -> bool:
    """Send email verification link with professional HTML template"""
```

## 4. Email Template Design

### Verification Email Template
- SmartyCrop logo and branding
- Personalized greeting with user name
- Large, prominent "Verify Email" button
- Verification link as plain text (backup)
- 24-hour expiration notice
- Security notice about not sharing the link
- Contact support information

## 5. Security Measures

1. **Token Security**:
   - 32-byte secure random tokens using `secrets.token_urlsafe(32)`
   - 24-hour expiration
   - Single-use tokens (marked as used after verification)

2. **Rate Limiting**:
   - Resend email: 1 per minute, max 5 per hour
   - Verification attempts: 10 per hour per IP
   - Login attempts for unverified: Standard rate limits apply

3. **Protected Routes**:
   - Middleware to check email_verified for protected endpoints
   - Allow: auth routes, public routes
   - Block: extraction, payment, user settings (except email verification)

## 6. User Experience Enhancements

1. **Progress Indicator**:
   - Step 1: Create Account ✓
   - Step 2: Verify Email (current)
   - Step 3: Start Creating

2. **Auto-Redirect Flow**:
   - Verification pending page polls every 5 seconds
   - On successful verification:
     - Show success toast: "Email verified! Redirecting..."
     - Wait 2 seconds
     - Redirect to `/dashboard`
   - User sees welcome message on dashboard

3. **Unverified User Experience**:
   - Can log in but redirected to verification page
   - Dashboard shows banner: "Please verify your email to start creating"
   - Cannot access extraction features

## 7. Points System Integration

When email is verified:
1. Update user.email_verified = true
2. Add 10 points to user.points_balance
3. Create points transaction:
   ```python
   {
       "type": "bonus",
       "amount": 10,
       "description": "Welcome bonus - Email verified",
       "reference_type": "email_verification"
   }
   ```

## 8. Local Testing Setup

### MailHog Configuration
```yaml
# Add to docker-compose.yml
mailhog:
  image: mailhog/mailhog
  ports:
    - "1025:1025"  # SMTP server
    - "8025:8025"  # Web UI
  networks:
    - smartycrop-network
```

### Environment Variables
```env
# .env.development
SMTP_HOST=mailhog
SMTP_PORT=1025
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM_ADDRESS=noreply@smartycrop.com
SMTP_FROM_NAME=SmartyCrop
```

## 9. Testing Checklist

### Automated Tests
- [ ] Token generation and validation
- [ ] Email verification flow
- [ ] Points awarding logic
- [ ] Rate limiting
- [ ] Token expiration

### Manual Testing
- [ ] Sign up → Redirects to verification page ✓
- [ ] Verification page shows correct email ✓
- [ ] Resend email respects rate limits ✓
- [ ] Email appears in MailHog ✓
- [ ] Click verification link → Account activated ✓
- [ ] 10 points awarded after verification ✓
- [ ] **Auto-redirect to dashboard after verification** ✓
- [ ] Login with unverified → Redirects to verification ✓
- [ ] Expired token shows appropriate error ✓
- [ ] Protected routes blocked for unverified users ✓

## 10. Implementation Order

1. **Database Migration** - Create verification tokens table
2. **Backend Services** - Email verification service
3. **API Endpoints** - Implement verification endpoints
4. **Frontend Page** - Create verification pending component
5. **Update Auth Flow** - Modify login/register components
6. **Email Templates** - Create HTML email template
7. **Testing** - Set up MailHog and test full flow
8. **Documentation** - Update API docs and user guides

## 11. Rollback Plan

If issues arise:
1. Feature flag to disable email verification requirement
2. Auto-verify all new users if flag is disabled
3. Existing unverified users can be bulk verified via admin command
4. Revert to immediate points allocation on signup

## 12. Monitoring

Track these metrics:
- Email verification rate
- Time to verification (median)
- Resend email frequency
- Failed verification attempts
- Email delivery success rate