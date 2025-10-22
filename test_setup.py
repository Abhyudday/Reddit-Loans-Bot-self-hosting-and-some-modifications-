#!/usr/bin/env python3
"""
Test script to verify bot setup and configuration
Run this before deploying to Replit
"""

import os
import sys
from pathlib import Path

def test_files():
    """Check if all required files exist"""
    print("🔍 Checking required files...")
    
    required_files = [
        'main.py',
        'requirements.txt',
        '.replit',
        'replit.nix',
        '.env',
        'bot/__init__.py',
        'bot/config.py',
        'bot/database.py',
        'bot/loan_tracker.py'
    ]
    
    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)
            print(f"  ❌ Missing: {file}")
        else:
            print(f"  ✅ Found: {file}")
    
    if missing:
        print(f"\n❌ Missing {len(missing)} required file(s)")
        return False
    
    print("\n✅ All required files present")
    return True

def test_env():
    """Check environment variables"""
    print("\n🔍 Checking environment configuration...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = [
        'REDDIT_CLIENT_ID',
        'REDDIT_CLIENT_SECRET',
        'REDDIT_USERNAME',
        'REDDIT_PASSWORD',
        'SUBREDDIT'
    ]
    
    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing.append(var)
            print(f"  ❌ Missing: {var}")
        elif var == 'REDDIT_PASSWORD':
            print(f"  ✅ {var}: {'*' * len(value)}")
        else:
            print(f"  ✅ {var}: {value}")
    
    if missing:
        print(f"\n❌ Missing {len(missing)} environment variable(s)")
        print("\n💡 Add these to your .env file or Replit Secrets")
        return False
    
    print("\n✅ All environment variables configured")
    return True

def test_imports():
    """Check if required packages can be imported"""
    print("\n🔍 Checking Python packages...")
    
    packages = {
        'praw': 'praw',
        'dotenv': 'python-dotenv',
        'sqlite3': 'built-in'
    }
    
    missing = []
    for module, package in packages.items():
        try:
            __import__(module)
            print(f"  ✅ {module} ({package})")
        except ImportError:
            missing.append(package)
            print(f"  ❌ {module} ({package})")
    
    if missing:
        print(f"\n❌ Missing {len(missing)} package(s)")
        print("\n💡 Install with: pip install -r requirements.txt")
        return False
    
    print("\n✅ All packages installed")
    return True

def test_database():
    """Test database initialization"""
    print("\n🔍 Testing database...")
    
    try:
        from bot.database import Database
        
        # Create test database
        db = Database('test_loans.db')
        print("  ✅ Database created successfully")
        
        # Test creating a loan
        loan_id = db.create_loan(
            lender='test_lender',
            borrower='test_borrower',
            amount=100.0,
            currency='USD'
        )
        print(f"  ✅ Test loan created (ID: {loan_id})")
        
        # Test getting history
        history = db.get_user_history('test_borrower')
        print(f"  ✅ User history retrieved")
        
        # Clean up
        import os
        if os.path.exists('test_loans.db'):
            os.remove('test_loans.db')
            print("  ✅ Test database cleaned up")
        
        print("\n✅ Database tests passed")
        return True
        
    except Exception as e:
        print(f"\n❌ Database test failed: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("\n🔍 Testing configuration...")
    
    try:
        from bot.config import Config
        
        config = Config()
        print(f"  ✅ Client ID: {config.REDDIT_CLIENT_ID}")
        print(f"  ✅ Username: {config.REDDIT_USERNAME}")
        print(f"  ✅ Subreddit: {config.SUBREDDIT}")
        print(f"  ✅ User Agent: {config.USER_AGENT}")
        
        # Validate config
        try:
            Config.validate()
            print("\n✅ Configuration validation passed")
            return True
        except ValueError as e:
            print(f"\n❌ Configuration validation failed: {e}")
            return False
            
    except Exception as e:
        print(f"\n❌ Configuration test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Reddit Loans Bot - Setup Verification")
    print("=" * 60)
    
    tests = [
        ("Files", test_files),
        ("Environment", test_env),
        ("Packages", test_imports),
        ("Configuration", test_config),
        ("Database", test_database)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} test crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your bot is ready to deploy.")
        print("\n📝 Next steps:")
        print("  1. Add your Reddit password to .env file")
        print("  2. Set your subreddit name in .env file")
        print("  3. Upload to Replit")
        print("  4. Configure Replit Secrets")
        print("  5. Run the bot!")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\n💡 Common fixes:")
        print("  - Run: pip install -r requirements.txt")
        print("  - Check .env file exists and has correct values")
        print("  - Verify all bot/ files are present")
        return 1

if __name__ == "__main__":
    sys.exit(main())
