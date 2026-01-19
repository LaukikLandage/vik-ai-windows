#!/usr/bin/env python3
"""Fix malformed isinstance checks in Path.exists() calls"""

import re
from pathlib import Path

def fix_isinstance_checks(file_path):
    """Fix malformed isinstance checks"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    original = content
    
    # Pattern 1: if not VAR.exists() if isinstance(...) else VAR.exists():
    # Replace with: if not VAR.exists():
    content = re.sub(
        r'if\s+not\s+(\w+)\.exists\(\)\s+if isinstance\(\1,\s*Path\)\s+else\s+\1\.exists\(\):',
        r'if not \1.exists():',
        content
    )
    
    # Pattern 2: if VAR.exists() if isinstance(...) else VAR.exists():
    # Replace with: if VAR.exists():
    content = re.sub(
        r'if\s+(\w+)\.exists\(\)\s+if isinstance\(\1,\s*Path\)\s+else\s+\1\.exists\(\):',
        r'if \1.exists():',
        content
    )
    
    # Pattern 3: Handle more complex patterns
    # if condition if isinstance(...) else ...
    content = re.sub(
        r'(\w+)\.exists\(\)\s+if isinstance\(\1,\s*Path\)\s+else\s+\1\.exists\(\)',
        r'\1.exists()',
        content
    )
    
    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    """Fix all remaining isinstance check issues"""
    files = [
        'src/engine/graphrag_engine.py',
        'src/app.py',
    ]
    
    for file_path in files:
        full_path = Path(file_path)
        if full_path.exists():
            if fix_isinstance_checks(file_path):
                print(f"✅ Fixed isinstance checks in: {file_path}")
            else:
                print(f"⏭️  No isinstance checks to fix in: {file_path}")
        else:
            print(f"❌ Not found: {file_path}")

if __name__ == '__main__':
    main()
