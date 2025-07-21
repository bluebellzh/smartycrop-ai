#!/usr/bin/env python3
"""
Simple test to verify the sync database fix works structurally

This test focuses on the core fix without requiring all dependencies
"""

import sys
import os
import uuid
from datetime import datetime

# Add the API directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

def test_sync_database_structure():
    """Test the sync database structure without dependencies"""
    
    print("🔧 Testing Sync Database Fix Structure")
    print("=" * 50)
    
    # Test 1: Check if sync_database module can be imported
    print("\n1️⃣ Testing sync_database module structure...")
    
    try:
        # Read the sync_database file and check its structure
        sync_db_path = "api/app/core/sync_database.py"
        with open(sync_db_path, 'r') as f:
            content = f.read()
        
        # Check for key components
        required_components = [
            'sync_database_url = settings.database_url.replace("+asyncpg", "")',
            'sync_engine = create_engine(',
            'SyncSessionLocal = sessionmaker(',
            'def get_sync_db() -> Generator[Session, None, None]:',
            'psycopg2'  # Should use psycopg2 instead of asyncpg
        ]
        
        for component in required_components:
            if component in content:
                print(f"✅ Found: {component}")
            else:
                print(f"❌ Missing: {component}")
                return False
        
        # Check that async components are not present (except in comments)
        forbidden_components = [
            'from sqlalchemy.ext.asyncio import AsyncSession',
            'create_async_engine',
            'async def get_sync_db'
        ]
        
        for component in forbidden_components:
            if component in content:
                print(f"❌ Found forbidden component: {component}")
                return False
            else:
                print(f"✅ Correctly removed: {component}")
        
        # Check that AsyncSession is only mentioned in comments/docstrings
        if 'AsyncSession' in content:
            lines = content.split('\n')
            async_session_lines = [line for line in lines if 'AsyncSession' in line]
            
            # Check if it's only in docstrings or comments
            in_docstring = False
            comment_only = True
            
            for line in lines:
                if '"""' in line:
                    in_docstring = not in_docstring
                elif 'AsyncSession' in line:
                    if not (line.strip().startswith('#') or in_docstring):
                        comment_only = False
                        break
            
            if comment_only:
                print("✅ AsyncSession only mentioned in comments/docstrings")
            else:
                print("❌ AsyncSession found in code (not just comments/docstrings)")
                return False
        
        print("✅ sync_database module structure is correct")
        
    except Exception as e:
        print(f"❌ Error checking sync_database: {e}")
        return False
    
    # Test 2: Check background task structure
    print("\n2️⃣ Testing background task structure...")
    
    try:
        bg_task_path = "api/worker/tasks/background.py"
        with open(bg_task_path, 'r') as f:
            content = f.read()
        
        # Check for sync patterns
        sync_patterns = [
            'from app.core.sync_database import get_sync_db',
            'with next(get_sync_db()) as session:',
            'session.query(ExtractionJob)',
            'session.commit()'
        ]
        
        for pattern in sync_patterns:
            if pattern in content:
                print(f"✅ Found sync pattern: {pattern}")
            else:
                print(f"❌ Missing sync pattern: {pattern}")
                return False
        
        # Check that async patterns are removed (except in helper functions)
        async_patterns = [
            'async_context()',
            'await session',
            'AsyncSession'
        ]
        
        for pattern in async_patterns:
            if pattern in content:
                print(f"❌ Found async pattern (should be removed): {pattern}")
                return False
            else:
                print(f"✅ Correctly removed async pattern: {pattern}")
        
        print("✅ Background task structure is correct")
        
    except Exception as e:
        print(f"❌ Error checking background task: {e}")
        return False
    
    # Test 3: Check database URL conversion logic
    print("\n3️⃣ Testing database URL conversion...")
    
    test_cases = [
        {
            'input': 'postgresql+asyncpg://user:pass@localhost/db',
            'expected': 'postgresql://user:pass@localhost/db'
        },
        {
            'input': 'postgresql+asyncpg://localhost:5432/mydb',
            'expected': 'postgresql://localhost:5432/mydb'
        },
        {
            'input': 'postgresql://already_sync',
            'expected': 'postgresql://already_sync'
        }
    ]
    
    for test_case in test_cases:
        result = test_case['input'].replace('+asyncpg', '')
        if result == test_case['expected']:
            print(f"✅ URL conversion: {test_case['input']} -> {result}")
        else:
            print(f"❌ URL conversion failed: {test_case['input']} -> {result} (expected {test_case['expected']})")
            return False
    
    print("✅ Database URL conversion logic is correct")
    
    return True

def test_all_task_files():
    """Test all task files have been updated"""
    
    print("\n4️⃣ Testing all task files...")
    
    task_files = [
        'api/worker/tasks/background.py',
        'api/worker/tasks/extraction.py',
        'api/worker/tasks/webhook.py',
        'api/worker/tasks/cleanup.py'
    ]
    
    for task_file in task_files:
        try:
            with open(task_file, 'r') as f:
                content = f.read()
            
            # Check for sync patterns
            if 'get_sync_db' in content:
                print(f"✅ {task_file} uses sync database")
            else:
                print(f"❌ {task_file} missing sync database")
                return False
            
            # Check that async patterns are removed
            if 'async_context()' in content:
                print(f"❌ {task_file} still has async_context()")
                return False
            
            if 'AsyncSession' in content:
                print(f"❌ {task_file} still has AsyncSession")
                return False
                
        except Exception as e:
            print(f"❌ Error checking {task_file}: {e}")
            return False
    
    print("✅ All task files have been updated correctly")
    return True

def main():
    print("🧪 SQLAlchemy Sync Database Fix - Structure Test")
    print("=" * 60)
    print("This test verifies that the sync database fix has been")
    print("properly implemented without requiring dependencies.")
    print("=" * 60)
    
    success = True
    
    # Run all tests
    success &= test_sync_database_structure()
    success &= test_all_task_files()
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 SUCCESS: Sync Database Fix Structure is Correct!")
        print("=" * 60)
        print("✅ sync_database.py properly configured for sync operations")
        print("✅ Background tasks use sync database sessions")
        print("✅ All async patterns have been removed")
        print("✅ Database URL conversion logic is correct")
        print("✅ All task files have been updated")
        print("=" * 60)
        print("🚀 The fix should resolve the greenlet/async issue!")
        print("=" * 60)
        return 0
    else:
        print("\n" + "=" * 60)
        print("❌ FAILURE: Fix structure has issues")
        print("=" * 60)
        print("Please check the error messages above for details")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())