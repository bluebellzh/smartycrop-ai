#!/bin/bash

echo "Testing admin dashboard with curl..."

# Login
echo "1. Logging in..."
LOGIN_RESP=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"crystalzhang@outlook.com\",\"password\":\"$1\"}")

TOKEN=$(echo $LOGIN_RESP | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "Login failed!"
  echo $LOGIN_RESP
  exit 1
fi

echo "Got token: ${TOKEN:0:50}..."

# Test dashboard
echo -e "\n2. Testing admin dashboard..."
curl -v http://localhost:8000/api/v1/admin/dashboard \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/json" \
  -H "Origin: http://localhost:3000" 2>&1 | grep -v "^[*>]" | head -50