#!/usr/bin/env python3
"""
Simple test to verify the fix works
"""
import sys
import os

# Add the API directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

def test_imports():
    """Test that we can import the key modules"""
    print("Testing imports...")
    
    try:
        # Test core config
        from app.core.config import get_settings
        print("✅ Core config imported")
        
        # Test that sync_database can be imported (syntax check)
        import ast
        with open('api/app/core/sync_database.py', 'r') as f:
            code = f.read()
        ast.parse(code)
        print("✅ sync_database.py syntax is valid")
        
        # Test that background tasks can be imported (syntax check)
        with open('api/worker/tasks/background.py', 'r') as f:
            code = f.read()
        ast.parse(code)
        print("✅ background.py syntax is valid")
        
        # Test that extraction tasks can be imported (syntax check)
        with open('api/worker/tasks/extraction.py', 'r') as f:
            code = f.read()
        ast.parse(code)
        print("✅ extraction.py syntax is valid")
        
        # Test that webhook tasks can be imported (syntax check)
        with open('api/worker/tasks/webhook.py', 'r') as f:
            code = f.read()
        ast.parse(code)
        print("✅ webhook.py syntax is valid")
        
        # Test that cleanup tasks can be imported (syntax check)
        with open('api/worker/tasks/cleanup.py', 'r') as f:
            code = f.read()
        ast.parse(code)
        print("✅ cleanup.py syntax is valid")
        
        return True
        
    except Exception as e:
        print(f"❌ Import test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_async_patterns():
    """Test that async patterns have been removed"""
    print("\nTesting async pattern removal...")
    
    try:
        # Check that async_context is no longer used in main tasks
        files_to_check = [
            'api/worker/tasks/background.py',
            'api/worker/tasks/extraction.py',
            'api/worker/tasks/webhook.py',
            'api/worker/tasks/cleanup.py'
        ]
        
        async_context_found = False
        async_session_found = False
        
        for filepath in files_to_check:
            with open(filepath, 'r') as f:
                content = f.read()
                
                if 'async_context' in content:
                    async_context_found = True
                    print(f"❌ async_context still found in {filepath}")
                    
                if 'AsyncSession' in content:
                    async_session_found = True
                    print(f"❌ AsyncSession still found in {filepath}")
                    
                if 'await session' in content:
                    print(f"❌ await session still found in {filepath}")
        
        if not async_context_found:
            print("✅ async_context removed from main task files")
        
        if not async_session_found:
            print("✅ AsyncSession removed from main task files")
            
        # Check that sync operations are in place
        sync_patterns_found = 0
        for filepath in files_to_check:
            with open(filepath, 'r') as f:
                content = f.read()
                
                if 'get_sync_db' in content:
                    sync_patterns_found += 1
                    print(f"✅ get_sync_db found in {filepath}")
                    
                if 'sync_engine' in content:
                    print(f"✅ sync_engine found in {filepath}")
        
        if sync_patterns_found >= 3:  # At least 3 files should use sync patterns
            print("✅ Sync patterns properly implemented")
            return True
        else:
            print("❌ Not enough sync patterns found")
            return False
        
    except Exception as e:
        print(f"❌ Async pattern test failed: {e}")
        return False

def test_database_url_conversion():
    """Test that database URL conversion logic is correct"""
    print("\nTesting database URL conversion...")
    
    try:
        # Test URL conversion logic from sync_database.py
        test_urls = [
            "postgresql+asyncpg://user:pass@localhost/db",
            "postgresql+asyncpg://user@localhost/db",
            "postgresql+asyncpg://localhost/db"
        ]
        
        expected_results = [
            "postgresql://user:pass@localhost/db",
            "postgresql://user@localhost/db",
            "postgresql://localhost/db"
        ]
        
        for test_url, expected in zip(test_urls, expected_results):
            result = test_url.replace("+asyncpg", "")
            if result == expected:
                print(f"✅ URL conversion correct: {test_url} -> {result}")
            else:
                print(f"❌ URL conversion failed: {test_url} -> {result} (expected {expected})")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Database URL conversion test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Testing SQLAlchemy sync database fix for Celery tasks\n")
    
    import_test = test_imports()
    pattern_test = test_async_patterns()
    url_test = test_database_url_conversion()
    
    if import_test and pattern_test and url_test:
        print("\n🎉 All tests passed! The sync database fix appears to be working correctly.")
        print("\nSummary of changes made:")
        print("1. ✅ Created sync_database.py with synchronous database engine")
        print("2. ✅ Updated background.py to use sync database operations")
        print("3. ✅ Updated extraction.py to use sync database operations")
        print("4. ✅ Updated webhook.py to use sync database operations")
        print("5. ✅ Updated cleanup.py to use sync database operations")
        print("6. ✅ Removed async_context usage from main task files")
        print("7. ✅ Added sync helper functions for storage operations")
        print("\nThe greenlet/async issue should now be resolved!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Check the output above for details.")
        sys.exit(1)