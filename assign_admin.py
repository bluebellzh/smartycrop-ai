#!/usr/bin/env python3
"""Assign admin role to a user"""
import asyncio
import psycopg2
from psycopg2.extras import RealDictCursor

# Database connection parameters
db_config = {
    "host": "localhost",
    "port": 5432,
    "database": "iconextractor",
    "user": "postgres",
    "password": "admin123"
}

def assign_admin_role(email):
    """Assign admin role to user by email"""
    try:
        conn = psycopg2.connect(**db_config)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Update user role to admin
        cursor.execute(
            "UPDATE users SET role = 'admin' WHERE email = %s RETURNING id, email, role",
            (email,)
        )
        
        result = cursor.fetchone()
        
        if result:
            conn.commit()
            print(f"✅ Successfully assigned admin role to {result['email']}")
            print(f"   User ID: {result['id']}")
            print(f"   Role: {result['role']}")
        else:
            print(f"❌ User with email {email} not found")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    assign_admin_role("your-email@example.com")