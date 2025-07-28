# Apple Sign In Setup Guide

This guide explains how to configure Apple Sign In for SmartCrop AI.

## Prerequisites

1. Apple Developer Account ($99/year)
2. A domain with HTTPS enabled (for production)
3. Access to Apple Developer Console

## Configuration Steps

### 1. Apple Developer Console Setup

1. **Sign in** to [Apple Developer Console](https://developer.apple.com/)

2. **Create an App ID** (if not already created):
   - Go to Certificates, Identifiers & Profiles → Identifiers
   - Click the + button
   - Select "App IDs" and continue
   - Select "App" as the type
   - Fill in:
     - Description: SmartCrop AI
     - Bundle ID: com.yourcompany.smartcropai (reverse domain format)
   - Enable "Sign In with Apple" capability
   - Click Continue and Register

3. **Create a Service ID** (for web authentication):
   - Go to Certificates, Identifiers & Profiles → Identifiers
   - Click the + button
   - Select "Services IDs" and continue
   - Fill in:
     - Description: SmartCrop AI Web
     - Identifier: com.yourcompany.smartcropai.web (this will be your CLIENT_ID)
   - Click Continue and Register

4. **Configure the Service ID**:
   - Click on your newly created Service ID
   - Check "Sign In with Apple"
   - Click Configure
   - Primary App ID: Select your App ID from step 2
   - Domains and Subdomains: Add your domains
     - For development: `localhost`
     - For production: `yourdomain.com`
   - Return URLs: Add callback URLs
     - For development: `http://localhost:3000/auth/apple/callback`
     - For production: `https://yourdomain.com/auth/apple/callback`
   - Click Next, then Done, then Continue, then Save

5. **Create a Private Key**:
   - Go to Certificates, Identifiers & Profiles → Keys
   - Click the + button
   - Key Name: SmartCrop AI Sign In Key
   - Check "Sign In with Apple"
   - Click Configure and select your Primary App ID
   - Click Continue, then Register
   - **Download the key file** (you can only download it once!)
   - Note the Key ID shown on the screen

### 2. Backend Configuration

1. **Store the private key** securely on your server
   ```bash
   # Create a secure directory
   mkdir -p /etc/smartcrop/keys
   
   # Copy the key file (rename for clarity)
   cp ~/Downloads/AuthKey_XXXXXXXXXX.p8 /etc/smartcrop/keys/apple_signin_key.p8
   
   # Set appropriate permissions
   chmod 600 /etc/smartcrop/keys/apple_signin_key.p8
   ```

2. **Update environment variables** in your `.env` file:
   ```env
   # Apple Sign In Configuration
   APPLE_CLIENT_ID=com.yourcompany.smartcropai.web
   APPLE_TEAM_ID=XXXXXXXXXX  # Your 10-character Team ID
   APPLE_KEY_ID=XXXXXXXXXX   # The Key ID from step 5
   APPLE_PRIVATE_KEY_PATH=/etc/smartcrop/keys/apple_signin_key.p8
   ```

3. **For Docker deployments**, mount the key file:
   ```yaml
   # In docker-compose.yml
   api:
     volumes:
       - /etc/smartcrop/keys:/etc/smartcrop/keys:ro
   ```

### 3. Frontend Configuration

1. **Update `.env.local`**:
   ```env
   NEXT_PUBLIC_APPLE_CLIENT_ID=com.yourcompany.smartcropai.web
   ```

2. **Ensure the Apple SDK is loaded** (already implemented in ProfessionalLoginPage.tsx)

### 4. Testing Apple Sign In

1. **Development Testing**:
   - Apple Sign In works on localhost
   - Must use Safari or a real device with Apple ID
   - Chrome/Firefox won't show the native Apple ID dialog

2. **Test with the provided test page**:
   ```bash
   # Update the APPLE_CLIENT_ID in test_apple_signin.html
   # Open in Safari
   open test_apple_signin.html
   ```

3. **Common Issues**:
   - **"Invalid client"**: Check that Service ID matches NEXT_PUBLIC_APPLE_CLIENT_ID
   - **"Invalid redirect_uri"**: Ensure callback URL is added in Apple Developer Console
   - **"Invalid grant"**: Authorization code expired or already used
   - **No popup appears**: Check browser popup blocker settings

### 5. Production Deployment

1. **SSL Certificate**: Apple Sign In requires HTTPS in production

2. **Update Return URLs** in Apple Developer Console for your production domain

3. **Security Considerations**:
   - Keep private key secure
   - Rotate keys periodically
   - Monitor for suspicious authentication attempts

### 6. User Experience Notes

- First-time users can choose to hide their email
- Apple provides a relay email if user chooses to hide their email
- Name is only provided on first authentication
- Store user data from first authentication

## Troubleshooting

### Backend Issues

1. **JWT Verification Fails**:
   ```python
   # Check these common issues:
   - Correct APPLE_CLIENT_ID (audience)
   - Correct APPLE_TEAM_ID (issuer contains this)
   - Private key file is accessible
   - Token hasn't expired (5 minute validity)
   ```

2. **Key File Not Found**:
   ```bash
   # Verify file exists and permissions
   ls -la /etc/smartcrop/keys/apple_signin_key.p8
   ```

### Frontend Issues

1. **Button Doesn't Appear**:
   ```javascript
   // Check console for errors
   // Ensure SDK is loaded before init
   if (window.AppleID) {
     AppleID.auth.init({...})
   }
   ```

2. **Popup Blocked**:
   - Must be triggered by user action
   - Check browser popup settings

## Resources

- [Apple Sign In Documentation](https://developer.apple.com/sign-in-with-apple/)
- [Apple Sign In REST API](https://developer.apple.com/documentation/sign_in_with_apple/sign_in_with_apple_rest_api)
- [JWT Verification](https://developer.apple.com/documentation/sign_in_with_apple/sign_in_with_apple_rest_api/verifying_a_user)