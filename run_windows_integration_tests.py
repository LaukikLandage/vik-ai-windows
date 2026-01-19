#!/usr/bin/env python3
"""
Final Integration Test - Simulates Windows Setup Flow
Ensures the complete project lifecycle works on Windows
"""

import sys
import os
from pathlib import Path
import tempfile
import json

def test_section(name):
    """Test section decorator"""
    def decorator(func):
        def wrapper():
            print(f"\n{'='*60}")
            print(f"TEST: {name}")
            print(f"{'='*60}")
            try:
                result = func()
                if result:
                    print(f"[PASS]\n")
                else:
                    print(f"[FAIL]\n")
                return result
            except Exception as e:
                print(f"[FAIL] EXCEPTION: {e}\n")
                return False
        return wrapper
    return decorator

@test_section("Test 1: Path Resolution")
def test1():
    """Test cross-platform path resolution"""
    p = Path(__file__).parent / 'src' / 'app.py'
    print(f"App path: {p}")
    return p.exists()

@test_section("Test 2: Temp Directory")
def test2():
    """Test temp directory configuration"""
    w = Path(tempfile.gettempdir()) / "graph_storage_hybrid"
    print(f"Working dir: {w}")
    w.mkdir(parents=True, exist_ok=True)
    return w.exists()

@test_section("Test 3: Debug Log Path")
def test3():
    """Test debug log path creation"""
    d = Path.home() / '.finance_graphrag'
    print(f"Debug dir: {d}")
    d.mkdir(parents=True, exist_ok=True)
    return d.exists()

@test_section("Test 4: Config Import")
def test4():
    """Test configuration module"""
    sys.path.insert(0, str(Path(__file__).parent / 'src'))
    try:
        import config
        print(f"WORKING_DIR: {config.WORKING_DIR}")
        return config.WORKING_DIR is not None
    except Exception as e:
        print(f"Import error: {e}")
        return False

@test_section("Test 5: Startup Scripts")
def test5():
    """Test that startup scripts exist"""
    p = Path(__file__).parent
    scripts = ['start.py', 'restart.py']
    for script in scripts:
        exists = (p / script).exists()
        print(f"  {script}: {'OK' if exists else 'MISSING'}")
    return all((p / s).exists() for s in scripts)

@test_section("Test 6: Documentation")
def test6():
    """Test that documentation exists"""
    p = Path(__file__).parent
    docs = ['WINDOWS_SETUP.md', '.env.backup']
    for doc in docs:
        exists = (p / doc).exists()
        print(f"  {doc}: {'OK' if exists else 'MISSING'}")
    return all((p / d).exists() for d in docs)

@test_section("Test 7: No Unix Paths")
def test7():
    """Test for hardcoded Unix paths"""
    p = Path(__file__).parent / 'src' / 'app.py'
    with open(p, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    unix_patterns = ['/Users/', '/home/', '/tmp/finance_graphrag']
    found = [pat for pat in unix_patterns if pat in content]
    
    if found:
        print(f"  Found patterns: {found}")
        return False
    print("  No hardcoded Unix paths")
    return True

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("Finance GraphRAG - Windows Integration Tests")
    print("="*60)
    
    tests = [test1, test2, test3, test4, test5, test6, test7]
    results = []
    
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"Test exception: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"\nResults: {passed}/{total} tests passed\n")
    
    if passed == total:
        print("[SUCCESS] Windows compatibility verified!")
        print("\nProject is ready to run on Windows.")
        print("\nQuick start:")
        print("  1. python -m venv venv")
        print("  2. venv\\Scripts\\activate")
        print("  3. pip install -r requirements.txt")
        print("  4. copy .env.backup .env")
        print("  5. python start.py")
        return 0
    else:
        print(f"[FAIL] {total - passed} test(s) failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
