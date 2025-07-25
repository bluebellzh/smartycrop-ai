#!/bin/bash

echo "=== Comprehensive API Test ==="

# Register a new user
EMAIL="apitest$(date +%s)@example.com"
echo "1. Registering user: $EMAIL"

REGISTER=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$EMAIL\",\"password\":\"Test1234!\",\"full_name\":\"API Test\"}")

TOKEN=$(echo "$REGISTER" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "❌ Registration failed"
  exit 1
fi

echo "✅ Registration successful"

# Test each endpoint
echo -e "\n2. Testing GET /users/me"
curl -s -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer $TOKEN" | grep -q "email" && echo "✅ Success" || echo "❌ Failed"

echo -e "\n3. Testing POST /users/me/purchase-points"
PURCHASE=$(curl -s -X POST http://localhost:8000/api/v1/users/me/purchase-points \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"points_amount":10,"payment_method":"stripe"}')

PAYMENT_ID=$(echo "$PURCHASE" | grep -o '"payment_intent_id":"[^"]*' | cut -d'"' -f4)
if [ ! -z "$PAYMENT_ID" ]; then
  echo "✅ Success - Payment ID: ${PAYMENT_ID:0:30}..."
else
  echo "❌ Failed"
  echo "$PURCHASE"
fi

echo -e "\n4. Testing POST /users/me/complete-payment"
if [ ! -z "$PAYMENT_ID" ]; then
  COMPLETE=$(curl -s -X POST "http://localhost:8000/api/v1/users/me/complete-payment/$PAYMENT_ID" \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json")
  echo "$COMPLETE" | grep -q "success" && echo "✅ Success" || echo "❌ Failed: $COMPLETE"
fi

echo -e "\n5. Testing POST /users/me/subscribe"
SUBSCRIBE=$(curl -s -X POST http://localhost:8000/api/v1/users/me/subscribe \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -H "Origin: http://localhost:3001" \
  -d '{"plan_id":"monthly_40","payment_method":"stripe"}' \
  -w "\nHTTP_STATUS:%{http_code}")

HTTP_STATUS=$(echo "$SUBSCRIBE" | grep "HTTP_STATUS:" | cut -d: -f2)
RESPONSE=$(echo "$SUBSCRIBE" | grep -v "HTTP_STATUS:")

if [ "$HTTP_STATUS" = "200" ]; then
  echo "✅ Success"
  echo "Response: ${RESPONSE:0:100}..."
else
  echo "❌ Failed with status: $HTTP_STATUS"
  echo "Response: $RESPONSE"
fi

echo -e "\n6. Testing CORS headers"
curl -s -I -X OPTIONS http://localhost:8000/api/v1/users/me/subscribe \
  -H "Origin: http://localhost:3001" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: authorization,content-type" | grep -q "access-control-allow-origin" && echo "✅ CORS headers present" || echo "❌ CORS headers missing"

echo -e "\n=== Test Complete ===="