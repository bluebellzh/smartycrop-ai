#!/bin/bash

echo "=== Testing Subscription Endpoint ==="

# First, login to get a valid token
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}')

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$ACCESS_TOKEN" ]; then
  echo "❌ Failed to login. Creating new user..."
  
  REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
    -H "Content-Type: application/json" \
    -d '{"email":"subtest@example.com","password":"Test1234!","full_name":"Subscription Test"}')
  
  ACCESS_TOKEN=$(echo "$REGISTER_RESPONSE" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
fi

if [ -z "$ACCESS_TOKEN" ]; then
  echo "❌ Failed to get access token"
  exit 1
fi

echo "✅ Got access token"

echo -e "\nTesting subscription endpoint..."
curl -X POST http://localhost:8000/api/v1/users/me/subscribe \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Origin: http://localhost:3001" \
  -d '{"plan_id":"monthly_40","payment_method":"stripe"}' \
  -v 2>&1 | grep -E "(HTTP|access-control|detail|error)" | head -20