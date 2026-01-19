#!/usr/bin/env python3
"""
Windows Compatibility Test Script
Verifies that Finance GraphRAG is ready to run on Windows
"""

import sys
import os
import subprocess
import platform
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

def print_header(msg):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"  {msg}")
    print(f"{'='*60}\n")

def check_success(msg):
    """Print success message"""
    print(f"✅ {msg}")

def check_error(msg):
    """Print error message"""
    print(f"❌ {msg}")

def check_warning(msg):
    """Print warning message"""
    print(f"⚠️  {msg}")

def main():
    """Run all compatibility checks"""
    print_header("Finance GraphRAG - Windows Compatibility Check")
    
    # Check OS
    print("1. Checking Operating System...")
    os_name = platform.system()
    if os_name == 'Windows':
        check_success(f"Running on Windows {platform.release()}")
    else:
        check_warning(f"Not running on Windows (current OS: {os_name})")
    
    # Check Python version
    print("\n2. Checking Python Version...")
    if sys.version_info >= (3, 8):
        check_success(f"Python {sys.version.split()[0]} (3.8+ required)")
    else:
        check_error(f"Python {sys.version.split()[0]} is too old (3.8+ required)")
        return False
    
    # Check virtual environment
    print("\n3. Checking Virtual Environment...")
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        check_success("Running inside a virtual environment")
    else:
        check_warning("NOT running in a virtual environment (consider using one)")
    
    # Check required modules
    print("\n4. Checking Required Python Packages...")
    required_modules = [
        'fastapi',
        'streamlit',
        'neo4j',
        'openai',
        'pymupdf',
        'requests',
        'pathlib',  # Built-in
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            check_success(f"  {module}")
        except ImportError:
            check_error(f"  {module} - NOT INSTALLED")
            missing.append(module)
    
    if missing:
        print(f"\n  Missing packages: {', '.join(missing)}")
        print(f"  Install with: pip install -r requirements.txt")
        return False
    
    # Check file paths
    print("\n5. Checking File Paths...")
    project_root = Path(__file__).parent
    
    critical_files = {
        'src/app.py': 'Main FastAPI application',
        'src/streamlit_app.py': 'Streamlit frontend',
        'src/config.py': 'Configuration module',
        'requirements.txt': 'Dependencies list',
        '.env.backup': 'Environment template',
    }
    
    missing_files = []
    for file_path, description in critical_files.items():
        full_path = project_root / file_path
        if full_path.exists():
            check_success(f"  {file_path}")
        else:
            check_error(f"  {file_path} - MISSING")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n  Missing files: {', '.join(missing_files)}")
        return False
    
    # Check for hardcoded paths
    print("\n6. Checking for Hardcoded Unix Paths...")
    unix_path_patterns = [
        ('/Users/', 'macOS user directory'),
        ('/home/', 'Linux user directory'),
        ('/tmp/finance_graphrag', 'Hardcoded temp path'),
        ('lsof -ti', 'Unix-only command'),
    ]
    
    problem_files = []
    for pattern, description in unix_path_patterns:
        # Check Python files
        for py_file in project_root.glob('src/**/*.py'):
            try:
                with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    if pattern in content:
                        problem_files.append(f"  {py_file.relative_to(project_root)}: contains '{pattern}'")
            except:
                pass
    
    if problem_files:
        check_warning("Found potential Unix-specific paths:")
        for problem in problem_files[:5]:  # Show first 5
            print(f"    {problem}")
        if len(problem_files) > 5:
            print(f"    ... and {len(problem_files) - 5} more")
    else:
        check_success("No hardcoded Unix paths detected")
    
    # Check configuration file
    print("\n7. Checking Configuration...")
    env_file = project_root / '.env'
    env_backup = project_root / '.env.backup'
    
    if not env_file.exists() and env_backup.exists():
        check_warning(".env not found, but .env.backup exists")
        print("  To configure: copy .env.backup .env")
    elif env_file.exists():
        check_success(".env configuration file found")
    else:
        check_error(".env configuration not found")
    
    # Check Neo4j connectivity (if available)
    print("\n8. Checking Neo4j (Optional)...")
    try:
        result = subprocess.run(['docker', '--version'], 
                              capture_output=True, 
                              text=True,
                              timeout=2)
        if result.returncode == 0:
            check_success("Docker is installed")
            
            # Check if Neo4j container is running
            try:
                result = subprocess.run(['docker', 'ps', '--filter', 'name=neo4j'],
                                      capture_output=True,
                                      text=True,
                                      timeout=5)
                if 'neo4j' in result.stdout:
                    check_success("Neo4j container is running")
                else:
                    check_warning("Neo4j container not running (start with docker run...)")
            except:
                check_warning("Could not check Neo4j status")
        else:
            check_warning("Docker not properly installed")
    except:
        check_warning("Docker not available (required for Neo4j)")
    
    # Summary
    print_header("Compatibility Check Summary")
    
    if missing or missing_files or (len(problem_files) > 10):
        print("❌ Issues found that need to be fixed before running.\n")
        return False
    else:
        print("✅ All critical checks passed!\n")
        print("Next steps:")
        print("  1. Configure: copy .env.backup .env")
        print("  2. Start Neo4j: docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:latest")
        print("  3. Run: python start.py")
        print("  4. Visit: http://localhost:8501\n")
        return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
