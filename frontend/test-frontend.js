// Quick test to check for frontend errors
const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({ 
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox'] 
  });
  const page = await browser.newPage();
  
  const errors = [];
  const logs = [];
  
  // Listen for console messages
  page.on('console', msg => {
    const text = msg.text();
    logs.push(`[${msg.type()}] ${text}`);
    if (msg.type() === 'error') {
      errors.push(text);
    }
  });
  
  // Listen for page errors
  page.on('pageerror', error => {
    errors.push(`Page error: ${error.message}`);
  });
  
  try {
    console.log('Loading page...');
    await page.goto('http://localhost:3000', { 
      waitUntil: 'networkidle2',
      timeout: 10000 
    });
    
    // Wait a bit for any async operations
    await page.waitForTimeout(2000);
    
    // Check if the app rendered
    const rootContent = await page.evaluate(() => {
      const root = document.getElementById('root');
      return root ? root.innerHTML.substring(0, 100) : 'No root element';
    });
    
    console.log('\n=== Page Load Results ===');
    console.log('Root content:', rootContent);
    
    if (errors.length > 0) {
      console.log('\n=== ERRORS FOUND ===');
      errors.forEach(err => console.log('ERROR:', err));
    } else {
      console.log('\n✅ No errors detected');
    }
    
    if (logs.length > 0) {
      console.log('\n=== Console Logs ===');
      logs.forEach(log => console.log(log));
    }
    
    // Check for Sign in button
    const hasSignInButton = await page.evaluate(() => {
      const buttons = Array.from(document.querySelectorAll('button'));
      return buttons.some(btn => btn.textContent?.includes('Sign in'));
    });
    
    console.log('\n=== UI Check ===');
    console.log('Sign in button present:', hasSignInButton);
    
  } catch (error) {
    console.error('Test error:', error.message);
  } finally {
    await browser.close();
    process.exit(errors.length > 0 ? 1 : 0);
  }
})();