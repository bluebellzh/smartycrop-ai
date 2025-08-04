#!/bin/bash

echo "Testing CORS on admin endpoints..."

# First, login to get token
echo -e "\n1. Login to get token..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"crystalzhang@outlook.com","password":"'$1'"}'
)

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "Login failed. Response:"
  echo $LOGIN_RESPONSE
  exit 1
fi

echo "Got token: ${TOKEN:0:20}..."

# Test admin dashboard with CORS
echo -e "\n2. Testing admin dashboard with CORS headers..."
curl -v http://localhost:8000/api/v1/admin/dashboard \
  -H "Authorization: Bearer $TOKEN" \
  -H "Origin: http://localhost:3000" \
  -H "Accept: application/json" \
  2>&1 | grep -E "< HTTP|< access-control|< date|dashboard|error" | head -20

# Test preflight
echo -e "\n3. Testing preflight request..."
curl -v -X OPTIONS http://localhost:8000/api/v1/admin/dashboard \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: GET" \
  -H "Access-Control-Request-Headers: Authorization" \
  2>&1 | grep -E "< HTTP|< access-control" | head -10