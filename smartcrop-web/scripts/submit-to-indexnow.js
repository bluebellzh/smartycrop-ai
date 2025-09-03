#!/usr/bin/env node

/**
 * Script to submit all site URLs to IndexNow
 * Run with: node scripts/submit-to-indexnow.js
 */

const INDEXNOW_KEY = 'c2f78283b00543b89e7a26a9e2e6a0f9'
const HOST = 'www.smartycrop.com'

async function submitToIndexNow() {
  const urls = [
    // Main pages
    `https://${HOST}/`,
    `https://${HOST}/about`,
    `https://${HOST}/pricing`,
    `https://${HOST}/blog`,
    `https://${HOST}/help`,
    `https://${HOST}/contact`,
    `https://${HOST}/privacy`,
    `https://${HOST}/terms`,
    `https://${HOST}/dashboard`,
    `https://${HOST}/styles`,
    `https://${HOST}/batch`,
    
    // Feature pages
    `https://${HOST}/free-background-remover`,
    `https://${HOST}/portrait-background-removal`,
    `https://${HOST}/icon-background-removal`,
    `https://${HOST}/batch-background-removal`,
    `https://${HOST}/ai-background-removal`,
    `https://${HOST}/ecommerce-background-removal`,
    `https://${HOST}/headshot-background-removal`,
    `https://${HOST}/transparent-background-maker`,
    `https://${HOST}/photo-background-changer`,
    `https://${HOST}/cut-out-image`,
    `https://${HOST}/real-estate-photo-editing`,
    
    // Style pages
    `https://${HOST}/oil-painting-generator`,
    `https://${HOST}/watercolor-portrait-generator`,
    `https://${HOST}/one-line-art-generator`,
    `https://${HOST}/faceless-portrait-custom`,
    `https://${HOST}/pet-memorial-portrait`,
    `https://${HOST}/couple-portrait-from-photo`,
  ]

  const submission = {
    host: HOST,
    key: INDEXNOW_KEY,
    keyLocation: `https://${HOST}/${INDEXNOW_KEY}.txt`,
    urlList: urls
  }

  console.log(`Submitting ${urls.length} URLs to IndexNow...`)

  // Submit to Bing IndexNow
  try {
    const response = await fetch('https://www.bing.com/indexnow', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(submission),
    })

    if (response.ok) {
      console.log('✅ Successfully submitted to Bing IndexNow')
    } else {
      console.error('❌ Failed to submit to Bing IndexNow:', response.status, response.statusText)
      const text = await response.text()
      if (text) console.error('Response:', text)
    }
  } catch (error) {
    console.error('❌ Error submitting to Bing IndexNow:', error.message)
  }

  // Submit to Yandex
  try {
    const response = await fetch('https://yandex.com/indexnow', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(submission),
    })

    if (response.ok) {
      console.log('✅ Successfully submitted to Yandex IndexNow')
    } else {
      console.error('❌ Failed to submit to Yandex IndexNow:', response.status, response.statusText)
    }
  } catch (error) {
    console.error('❌ Error submitting to Yandex IndexNow:', error.message)
  }

  console.log('\nIndexNow submission complete!')
  console.log('Key verification file: https://www.smartycrop.com/' + INDEXNOW_KEY + '.txt')
}

// Run the submission
submitToIndexNow().catch(console.error)