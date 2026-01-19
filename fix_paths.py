#!/usr/bin/env python3
"""Fix all remaining path issues in the GraphRAG project"""

import re
import os
from pathlib import Path

def fix_file(file_path):
    """Fix path issues in a single file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # Fix 1: Replace 'DEBUG_LOG_PATH' string literal with DEBUG_LOG_PATH variable
    content = re.sub(r"with open\('DEBUG_LOG_PATH'", "with open(DEBUG_LOG_PATH", content)
    
    # Fix 2: Replace os.path.join(self.working_dir, ...) with Path(self.working_dir) / ...
    # Pattern: os.path.join(self.working_dir, "filename")
    content = re.sub(
        r'os\.path\.join\(self\.working_dir,\s*"([^"]+)"\)',
        r'Path(self.working_dir) / "\1"',
        content
    )
    
    # Fix 3: Replace os.path.exists with Path.exists()
    content = re.sub(
        r'if\s+os\.path\.exists\(',
        r'if Path(',
        content
    )
    content = re.sub(
        r'if\s+not\s+os\.path\.exists\(',
        r'if not Path(',
        content
    )
    
    # Fix 4: Replace os.path.dirname/abspath patterns in sys.path
    # Pattern: sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    content = re.sub(
        r'sys\.path\.insert\(0,\s*os\.path\.dirname\(os\.path\.dirname\(os\.path\.abspath\(__file__\)\)\)\)',
        r'sys.path.insert(0, str(Path(__file__).parent.parent))',
        content
    )
    
    # Pattern: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    content = re.sub(
        r'sys\.path\.insert\(0,\s*os\.path\.dirname\(os\.path\.abspath\(__file__\)\)\)',
        r'sys.path.insert(0, str(Path(__file__).parent))',
        content
    )
    
    # Pattern: sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
    content = re.sub(
        r"sys\.path\.insert\(0,\s*os\.path\.join\(os\.path\.dirname\(__file__\),\s*'src'\)\)",
        r"sys.path.insert(0, str(Path(__file__).parent / 'src'))",
        content
    )
    
    # Pattern: sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    content = re.sub(
        r"sys\.path\.insert\(0,\s*os\.path\.join\(os\.path\.dirname\(__file__\),\s*'\.\.'\)\)",
        r"sys.path.insert(0, str(Path(__file__).parent.parent))",
        content
    )
    
    # Fix 5: Replace os.path.join(os.path.dirname(__file__), ...)
    content = re.sub(
        r'os\.path\.join\(os\.path\.dirname\(__file__\),\s*"([^"]+)"\)',
        r'Path(__file__).parent / "\1"',
        content
    )
    
    # Fix 6: Replace os.path.join(os.path.dirname(os.path.dirname(__file__)), ...)
    content = re.sub(
        r'os\.path\.join\(os\.path\.dirname\(os\.path\.dirname\(__file__\)\),\s*"([^"]+)"\)',
        r'Path(__file__).parent.parent / "\1"',
        content
    )
    
    # Fix 7: Replace os.path.join(tempfile.gettempdir(), ...) with Path(tempfile.gettempdir()) / ...
    content = re.sub(
        r'os\.path\.join\(tempfile\.gettempdir\(\),\s*"([^"]+)"\)',
        r'Path(tempfile.gettempdir()) / "\1"',
        content
    )
    
    # Fix 8: Add Path import if not present
    if 'from pathlib import Path' not in content and 'import pathlib' not in content:
        # Find a good place to add the import (after first import)
        if 'import ' in content:
            # Insert after the first import line or after sys/os imports
            if 'import sys' in content:
                content = re.sub(r'(import sys\n)', r'\1from pathlib import Path\n', content)
            elif 'import os' in content:
                content = re.sub(r'(import os\n)', r'\1from pathlib import Path\n', content)
            else:
                # Find first import and add after it
                first_import_match = re.search(r'^(import .+\n)', content, re.MULTILINE)
                if first_import_match:
                    pos = first_import_match.end()
                    content = content[:pos] + 'from pathlib import Path\n' + content[pos:]
    
    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    """Main fix function"""
    files_to_fix = [
        'src/engine/graphrag_engine.py',
        'src/engine/supply_chain_reasoner.py',
        'src/engine/privacy_ingestor.py',
        'src/engine/privacy_graph_builder.py',
        'src/engine/executor.py',
        'src/engine/data_sync.py',
        'src/db/neo4j_db.py',
        'src/agents/privacy_analyst.py',
        'src/app.py',
        'src/utils.py',
        'src/health_check.py',
        'src/config.py',
        'view_database.py',
        'test_backend.py',
        'upload_all_data.py',
        'seed_semiconductor_ontology.py',
        'seed_financial_data.py',
        'seed_baseline_graph.py',
    ]
    
    for file_path in files_to_fix:
        full_path = Path(__file__).parent / file_path
        if full_path.exists():
            if fix_file(full_path):
                print(f"✅ Fixed: {file_path}")
            else:
                print(f"⏭️  No changes needed: {file_path}")
        else:
            print(f"❌ Not found: {file_path}")

if __name__ == '__main__':
    main()

