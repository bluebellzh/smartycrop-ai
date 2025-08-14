#!/usr/bin/env python3
"""
Manual payment completion script for local development
This simulates the webhook processing when Stripe CLI forwarding isn't working
"""

import requests
import sys

# Get the payment intent ID from the database
payment_intent_id = "pi_3RvMR5LRadWaWQXn0jjG4UUO"

# Get auth token (you need to be logged in)
print("Please provide your JWT token from the browser's localStorage (access_token):")
token = input().strip()

if not token:
    print("No token provided. Please login first and get the token from browser dev tools.")
    sys.exit(1)

# API endpoint
url = f"http://localhost:8000/api/v1/users/me/complete-payment/{payment_intent_id}"

# Headers
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

# Make the request
response = requests.post(url, headers=headers, json={})

if response.status_code == 200:
    print("✅ Payment completed successfully!")
    print("Points should now be added to your account.")
else:
    print(f"❌ Failed to complete payment: {response.status_code}")
    print(response.text)