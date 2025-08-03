#!/usr/bin/env python3
"""Grant admin role to a user by email address"""
import sys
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

def grant_admin(email):
    """Grant admin role to user by email"""
    try:
        conn = psycopg2.connect(**db_config)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # First check if user exists
        cursor.execute("SELECT id, email, role FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if not user:
            print(f"❌ User with email {email} not found")
            return False
            
        if user['role'] == 'admin':
            print(f"ℹ️  User {email} is already an admin")
            return True
        
        # Update user role to admin
        cursor.execute(
            "UPDATE users SET role = 'admin' WHERE email = %s RETURNING id, email, role",
            (email,)
        )
        
        result = cursor.fetchone()
        conn.commit()
        
        print(f"✅ Successfully granted admin role to {result['email']}")
        print(f"   User ID: {result['id']}")
        print(f"   Role: {result['role']}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    if len(sys.argv) != 2:
        print("Usage: python grant_admin.py <email>")
        print("Example: python grant_admin.py your-email@example.com")
        sys.exit(1)
    
    email = sys.argv[1]
    if grant_admin(email):
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()