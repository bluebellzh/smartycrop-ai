#!/usr/bin/env python3
"""Test payment flow to ensure backend updates points correctly"""

import requests
import json
import time

API_URL = "http://localhost:8000/api/v1"

def test_payment_flow():
    # 1. Register a test user
    print("1. Registering test user...")
    register_response = requests.post(
        f"{API_URL}/auth/register",
        json={
            "email": f"paytest{int(time.time())}@example.com",
            "password": "TestPassword123@",
            "full_name": "Payment Test User"
        }
    )
    
    if register_response.status_code != 200:
        print(f"Failed to register: {register_response.text}")
        return
    
    auth_data = register_response.json()
    access_token = auth_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # 2. Check initial balance
    print("\n2. Checking initial balance...")
    user_response = requests.get(f"{API_URL}/users/me", headers=headers)
    initial_balance = user_response.json()["points_balance"]
    print(f"Initial balance: {initial_balance}")
    
    # 3. Create payment intent
    print("\n3. Creating payment intent for 10 points...")
    payment_response = requests.post(
        f"{API_URL}/users/me/purchase-points",
        headers=headers,
        json={"points_amount": 10}
    )
    
    if payment_response.status_code != 200:
        print(f"Failed to create payment: {payment_response.text}")
        return
        
    payment_data = payment_response.json()
    payment_intent_id = payment_data["payment_intent_id"]
    print(f"Payment intent created: {payment_intent_id}")
    
    # 4. Complete payment
    print("\n4. Completing payment...")
    complete_response = requests.post(
        f"{API_URL}/users/me/complete-payment/{payment_intent_id}",
        headers=headers
    )
    
    if complete_response.status_code != 200:
        print(f"Failed to complete payment: {complete_response.text}")
        return
    
    print("Payment completed successfully")
    
    # 5. Check balance immediately
    print("\n5. Checking balance immediately after payment...")
    user_response = requests.get(f"{API_URL}/users/me", headers=headers)
    immediate_balance = user_response.json()["points_balance"]
    print(f"Balance immediately after: {immediate_balance}")
    
    # 6. Check balance after delay
    print("\n6. Waiting 1 second and checking again...")
    time.sleep(1)
    user_response = requests.get(f"{API_URL}/users/me", headers=headers)
    final_balance = user_response.json()["points_balance"]
    print(f"Balance after delay: {final_balance}")
    
    # Results
    print("\n=== RESULTS ===")
    print(f"Initial balance: {initial_balance}")
    print(f"Expected balance: {initial_balance + 10}")
    print(f"Immediate balance: {immediate_balance}")
    print(f"Final balance: {final_balance}")
    
    if final_balance == initial_balance + 10:
        print("✅ Payment flow working correctly!")
    else:
        print("❌ Payment flow not updating balance correctly")

if __name__ == "__main__":
    test_payment_flow()