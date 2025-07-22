// Simple script to check what's happening with the frontend
const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ headless: false });
  const page = await browser.newPage();
  
  // Listen for console messages
  page.on('console', msg => {
    console.log('Console:', msg.type(), msg.text());
  });
  
  // Listen for errors
  page.on('pageerror', error => {
    console.log('Page error:', error);
  });
  
  try {
    await page.goto('http://localhost:3000', { waitUntil: 'networkidle2' });
    console.log('Page loaded successfully');
    
    // Wait a bit to see if there are any async errors
    await page.waitForTimeout(3000);
    
    // Check if Sign in button exists
    const signInButton = await page.$('button:contains("Sign in")');
    console.log('Sign in button exists:', !!signInButton);
    
  } catch (error) {
    console.error('Error:', error);
  }
  
  // Keep browser open for inspection
  // await browser.close();
})();