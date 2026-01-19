#!/usr/bin/env python3
"""
Post-Installation Verification Script
Verifies Finance GraphRAG is properly set up for Windows
Run this AFTER: pip install -r requirements.txt
"""

import sys
import os
import subprocess
import time
from pathlib import Path

def log_success(msg):
    print(f"✅ {msg}")

def log_error(msg):
    print(f"❌ {msg}")

def log_info(msg):
    print(f"ℹ️  {msg}")

def log_section(msg):
    print(f"\n{'='*60}\n{msg}\n{'='*60}\n")

def main():
    """Verify post-installation setup"""
    log_section("Finance GraphRAG - Post-Installation Verification")
    
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    all_ok = True
    
    # 1. Check all required packages are installed
    log_section("1. Verifying Python Packages")
    
    required = [
        ('fastapi', 'FastAPI framework'),
        ('streamlit', 'Streamlit UI'),
        ('neo4j', 'Neo4j driver'),
        ('openai', 'OpenAI API'),
        ('pymupdf', 'PDF processing'),
        ('requests', 'HTTP requests'),
        ('pydantic', 'Data validation'),
        ('uvicorn', 'ASGI server'),
    ]
    
    for module_name, description in required:
        try:
            __import__(module_name)
            log_success(f"{description} ({module_name})")
        except ImportError:
            log_error(f"{description} ({module_name}) - NOT INSTALLED")
            all_ok = False
    
    if not all_ok:
        print("\n❌ Some packages are missing!")
        print("Run: pip install -r requirements.txt\n")
        return False
    
    # 2. Check configuration
    log_section("2. Configuration Files")
    
    env_file = project_root / '.env'
    env_backup = project_root / '.env.backup'
    
    if not env_file.exists():
        if env_backup.exists():
            log_info(".env not configured yet")
            print("  Setup with: copy .env.backup .env")
            print("  Then edit: .env")
        else:
            log_error("Neither .env nor .env.backup found!")
            all_ok = False
    else:
        log_success(".env configuration file exists")
    
    # 3. Check project structure
    log_section("3. Project Structure")
    
    required_dirs = [
        'src',
        'src/engine',
        'src/agents',
        'src/db',
        'src/mcp',
        'data',
    ]
    
    for dir_name in required_dirs:
        dir_path = project_root / dir_name
        if dir_path.exists():
            log_success(f"  {dir_name}/")
        else:
            log_error(f"  {dir_name}/ - MISSING")
            all_ok = False
    
    # 4. Check startup scripts
    log_section("4. Startup Scripts")
    
    scripts = {
        'start.py': 'Simple startup',
        'restart.py': 'Development with auto-reload',
        'check_windows_compatibility.py': 'Compatibility checker',
    }
    
    for script, description in scripts.items():
        script_path = project_root / script
        if script_path.exists():
            log_success(f"{description}: {script}")
        else:
            log_error(f"{description}: {script} - MISSING")
            all_ok = False
    
    # 5. Check for hardcoded paths
    log_section("5. Checking for Hardcoded Paths")
    
    suspicious_patterns = [
        '/Users/',
        '/home/',
        '/tmp/finance_graphrag',
        '\\tmp\\',
    ]
    
    found_issues = False
    
    # Scan Python files
    py_files = list(project_root.glob('src/**/*.py'))
    
    for py_file in py_files[:10]:  # Check first 10 files
        try:
            with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                for pattern in suspicious_patterns:
                    if pattern in content:
                        log_error(f"Found '{pattern}' in {py_file.relative_to(project_root)}")
                        found_issues = True
        except:
            pass
    
    if not found_issues:
        log_success("No hardcoded Unix paths detected")
    else:
        all_ok = False
    
    # 6. Performance recommendations
    log_section("6. Performance Recommendations")
    
    log_info("For best performance:")
    print("  • Allocate at least 8GB RAM to applications")
    print("  • Use SSD (much faster than HDD)")
    print("  • Close unnecessary background applications")
    print("  • For privacy, set RUN_MODE=LOCAL and install Ollama")
    print()
    
    # 7. Next steps
    log_section("7. Next Steps")
    
    if all_ok:
        print("✅ All checks passed! You're ready to run Finance GraphRAG.\n")
        print("Quick start:")
        print("  1. Create/configure .env:")
        print("     copy .env.backup .env")
        print()
        print("  2. Start Neo4j:")
        print("     docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:latest")
        print()
        print("  3. Start the application:")
        print("     python start.py")
        print()
        print("  4. Open browser to:")
        print("     http://localhost:8501")
        print()
        print("For more info, see: WINDOWS_SETUP.md")
        print()
        return True
    else:
        print("❌ Some issues need to be fixed.\n")
        print("Please:")
        print("  1. Install missing packages: pip install -r requirements.txt")
        print("  2. Check messages above for details")
        print("  3. Try running this script again")
        print()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
