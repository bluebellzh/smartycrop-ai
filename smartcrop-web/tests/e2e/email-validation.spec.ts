import { test, expect, Page } from '@playwright/test'
import { randomBytes } from 'crypto'

// Helper to generate unique email
const generateTestEmail = () => {
  const random = randomBytes(8).toString('hex')
  return `test_${random}@example.com`
}

// Helper to extract verification token from MailHog
async function getVerificationTokenFromMailHog(page: Page, email: string): Promise<string | null> {
  // Navigate to MailHog
  await page.goto('http://localhost:8025')
  
  // Wait for emails to load
  await page.waitForTimeout(1000)
  
  // Click on the email for our test user
  const emailRow = page.locator(`text=${email}`).first()
  if (await emailRow.isVisible()) {
    await emailRow.click()
    
    // Wait for email content to load
    await page.waitForTimeout(500)
    
    // Switch to iframe containing email content
    const iframe = page.frameLocator('iframe')
    
    // Look for verification link
    const verificationLink = await iframe.locator('a:has-text("Verify Email Address")').getAttribute('href')
    if (verificationLink) {
      // Extract token from URL
      const match = verificationLink.match(/verify-email\?token=([^&]+)/)
      return match ? match[1] : null
    }
  }
  
  return null
}

test.describe('Email Validation Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Clear any existing auth state
    await page.context().clearCookies()
    await page.evaluate(() => {
      localStorage.clear()
      sessionStorage.clear()
    })
  })

  test('Complete registration and email verification flow', async ({ page }) => {
    const testEmail = generateTestEmail()
    const testPassword = 'TestPassword123!'
    const testName = 'Test User'

    // 1. Navigate to login page
    await page.goto('http://localhost:3000/login')
    
    // 2. Switch to register mode
    await page.click('text=Create account')
    
    // 3. Fill registration form
    await page.fill('input[placeholder="John Doe"]', testName)
    await page.fill('input[placeholder="you@example.com"]', testEmail)
    await page.fill('input[placeholder="••••••••"]', testPassword)
    
    // 4. Submit registration
    await page.click('button[type="submit"]')
    
    // 5. Should redirect to email verification page
    await expect(page).toHaveURL('http://localhost:3000/verify-email')
    
    // 6. Verify page content
    await expect(page.locator('h1')).toContainText('Verify your email')
    await expect(page.locator('text=' + testEmail)).toBeVisible()
    await expect(page.locator('text=10 free credits')).toBeVisible()
    
    // 7. Check for auto-checking indicator
    await expect(page.locator('text=Checking verification status automatically')).toBeVisible()
    
    // 8. Open MailHog in new tab to get verification link
    const context = page.context()
    const mailhogPage = await context.newPage()
    const token = await getVerificationTokenFromMailHog(mailhogPage, testEmail)
    expect(token).toBeTruthy()
    
    // 9. Visit verification link in new tab
    const verifyPage = await context.newPage()
    await verifyPage.goto(`http://localhost:3000/verify-email/${token}`)
    
    // 10. Wait for verification success
    await expect(verifyPage.locator('h1')).toContainText('Email Verified!')
    await expect(verifyPage.locator('text=10 free credits')).toBeVisible()
    
    // 11. Original page should auto-detect verification and redirect
    await page.waitForURL('http://localhost:3000/dashboard', { timeout: 10000 })
    
    // 12. Verify user is logged in and has points
    await expect(page.locator('text=10 credits')).toBeVisible()
    
    // Close extra pages
    await mailhogPage.close()
    await verifyPage.close()
  })

  test('Resend verification email with rate limiting', async ({ page }) => {
    const testEmail = generateTestEmail()
    
    // Register user
    await page.goto('http://localhost:3000/login')
    await page.click('text=Create account')
    await page.fill('input[placeholder="John Doe"]', 'Test User')
    await page.fill('input[placeholder="you@example.com"]', testEmail)
    await page.fill('input[placeholder="••••••••"]', 'TestPassword123!')
    await page.click('button[type="submit"]')
    
    // Should be on verification page
    await expect(page).toHaveURL('http://localhost:3000/verify-email')
    
    // Test resend button
    const resendButton = page.locator('button:has-text("Resend verification email")')
    await expect(resendButton).toBeEnabled()
    
    // Click resend
    await resendButton.click()
    
    // Should show cooldown timer
    await expect(resendButton).toContainText('Resend in')
    await expect(resendButton).toBeDisabled()
    
    // Verify countdown works
    await page.waitForTimeout(2000)
    const buttonText = await resendButton.textContent()
    expect(buttonText).toMatch(/Resend in \d+s/)
  })

  test('Login with unverified account redirects to verification', async ({ page }) => {
    const testEmail = generateTestEmail()
    const testPassword = 'TestPassword123!'
    
    // First register
    await page.goto('http://localhost:3000/login')
    await page.click('text=Create account')
    await page.fill('input[placeholder="John Doe"]', 'Test User')
    await page.fill('input[placeholder="you@example.com"]', testEmail)
    await page.fill('input[placeholder="••••••••"]', testPassword)
    await page.click('button[type="submit"]')
    
    // Should be on verification page
    await expect(page).toHaveURL('http://localhost:3000/verify-email')
    
    // Logout (go back to login)
    await page.click('button:has-text("Back to Login")')
    
    // Now try to login
    await page.fill('input[placeholder="you@example.com"]', testEmail)
    await page.fill('input[placeholder="••••••••"]', testPassword)
    await page.click('button[type="submit"]')
    
    // Should redirect back to verification page
    await expect(page).toHaveURL('http://localhost:3000/verify-email')
    await expect(page.locator('text=' + testEmail)).toBeVisible()
  })

  test('Invalid verification token shows error', async ({ page }) => {
    // Navigate directly to invalid token
    await page.goto('http://localhost:3000/verify-email/invalid_token_123')
    
    // Should show error state
    await expect(page.locator('h1')).toContainText('Verification Failed')
    await expect(page.locator('text=Invalid or expired verification token')).toBeVisible()
    
    // Should have button to go to login
    const loginButton = page.locator('button:has-text("Go to Login")')
    await expect(loginButton).toBeVisible()
    
    // Click to go to login
    await loginButton.click()
    await expect(page).toHaveURL('http://localhost:3000/login')
  })

  test('Direct navigation to verification pending without email redirects', async ({ page }) => {
    // Try to go directly to verification pending page
    await page.goto('http://localhost:3000/verify-email')
    
    // Should redirect to login since no email in session
    await expect(page).toHaveURL('http://localhost:3000/login')
  })

  test('Email verification page UI elements', async ({ page }) => {
    const testEmail = generateTestEmail()
    
    // Register to get to verification page
    await page.goto('http://localhost:3000/login')
    await page.click('text=Create account')
    await page.fill('input[placeholder="John Doe"]', 'Test User')
    await page.fill('input[placeholder="you@example.com"]', testEmail)
    await page.fill('input[placeholder="••••••••"]', 'TestPassword123!')
    await page.click('button[type="submit"]')
    
    // Check all UI elements
    await expect(page.locator('svg.lucide-mail')).toBeVisible() // Mail icon
    await expect(page.locator('h1:has-text("Verify your email")')).toBeVisible()
    await expect(page.locator('text=We\'ve sent a verification email to:')).toBeVisible()
    await expect(page.locator(`text=${testEmail}`)).toBeVisible()
    await expect(page.locator('text=Click the link in the email')).toBeVisible()
    await expect(page.locator('text=10 free credits')).toBeVisible()
    await expect(page.locator('button:has-text("Resend verification email")')).toBeVisible()
    await expect(page.locator('text=Didn\'t receive the email?')).toBeVisible()
    await expect(page.locator('text=Checking verification status automatically')).toBeVisible()
    await expect(page.locator('.animate-pulse')).toBeVisible() // Pulsing indicator
  })
})

test.describe('Email Validation Error Handling', () => {
  test('Network error during verification shows appropriate message', async ({ page, context }) => {
    // Block API calls to simulate network error
    await context.route('**/api/v1/auth/verify-email/**', route => route.abort())
    
    // Navigate to verification with fake token
    await page.goto('http://localhost:3000/verify-email/fake_token')
    
    // Should show error state
    await expect(page.locator('h1')).toContainText('Verification Failed')
    await expect(page.locator('text=Failed to verify email')).toBeVisible()
  })

  test('Registration with existing email shows error', async ({ page }) => {
    const existingEmail = 'existing@example.com'
    
    // First registration
    await page.goto('http://localhost:3000/login')
    await page.click('text=Create account')
    await page.fill('input[placeholder="John Doe"]', 'First User')
    await page.fill('input[placeholder="you@example.com"]', existingEmail)
    await page.fill('input[placeholder="••••••••"]', 'TestPassword123!')
    await page.click('button[type="submit"]')
    
    // Go back and try again with same email
    await page.goto('http://localhost:3000/login')
    await page.click('text=Create account')
    await page.fill('input[placeholder="John Doe"]', 'Second User')
    await page.fill('input[placeholder="you@example.com"]', existingEmail)
    await page.fill('input[placeholder="••••••••"]', 'TestPassword123!')
    await page.click('button[type="submit"]')
    
    // Should show error
    await expect(page.locator('text=User with this email already exists')).toBeVisible()
  })
})