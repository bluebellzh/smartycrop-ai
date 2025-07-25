#!/bin/bash

echo "=== Testing Icon Extractor API Authentication ==="

# Generate unique email
EMAIL="apitest$(date +%s)@example.com"
PASSWORD="Test1234!"

echo -e "\n1. Registering new user..."
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\",\"full_name\":\"API Test User\"}")

echo "Response: $REGISTER_RESPONSE"

# Extract access token
ACCESS_TOKEN=$(echo "$REGISTER_RESPONSE" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$ACCESS_TOKEN" ]; then
  echo "❌ Registration failed. Trying login with existing user..."
  
  # Try login with test user
  LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email":"test@example.com","password":"test123"}')
  
  echo "Login Response: $LOGIN_RESPONSE"
  ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
fi

if [ -z "$ACCESS_TOKEN" ]; then
  echo "❌ Failed to get access token"
  exit 1
fi

echo "✅ Got access token: ${ACCESS_TOKEN:0:20}..."

echo -e "\n2. Testing authenticated endpoint (GET /users/me)..."
USER_RESPONSE=$(curl -s -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "User Response: $USER_RESPONSE"

echo -e "\n3. Testing points purchase..."
PURCHASE_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/users/me/purchase-points \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"points_amount":10,"payment_method":"stripe"}')

echo "Purchase Response: $PURCHASE_RESPONSE"

# Extract payment intent ID
PAYMENT_INTENT_ID=$(echo "$PURCHASE_RESPONSE" | grep -o '"payment_intent_id":"[^"]*' | cut -d'"' -f4)

if [ -z "$PAYMENT_INTENT_ID" ]; then
  echo "❌ Failed to create payment intent"
  exit 1
fi

echo "✅ Got payment intent: $PAYMENT_INTENT_ID"

echo -e "\n4. Testing payment completion..."
COMPLETE_RESPONSE=$(curl -s -X POST "http://localhost:8000/api/v1/users/me/complete-payment/$PAYMENT_INTENT_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json")

echo "Complete Payment Response: $COMPLETE_RESPONSE"

echo -e "\n5. Checking CORS headers..."
curl -s -I -X OPTIONS http://localhost:8000/api/v1/users/me/complete-payment/test \
  -H "Origin: http://localhost:3001" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: authorization,content-type" | grep -i "access-control"

echo -e "\n=== Test Complete ==="