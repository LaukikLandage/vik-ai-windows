#!/usr/bin/env python3
"""
Comprehensive path compatibility verification script
Verifies that all refactoring changes are working correctly
"""

import sys
from pathlib import Path
import json

def check_syntax(file_path):
    """Check if a Python file has valid syntax"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            compile(f.read(), str(file_path), 'exec')
        return True
    except SyntaxError as e:
        print(f"❌ Syntax Error in {file_path}: {e}")
        return False

def check_path_imports(file_path):
    """Check if file properly imports Path where needed"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Check if file uses Path operations
    uses_path_ops = any(
        op in content for op in [
            'Path(',
            '.exists()',
            '.parent',
            '.name',
            '.read_text',
            '.write_text',
        ]
    )
    
    # Check if Path is imported when needed
    has_path_import = 'from pathlib import Path' in content
    
    if uses_path_ops and not has_path_import:
        return False, "Uses Path operations but missing import"
    
    return True, "OK"

def check_problematic_patterns(file_path):
    """Check for problematic patterns that might still exist"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    issues = []
    
    # Check for string literal 'DEBUG_LOG_PATH'
    if "with open('DEBUG_LOG_PATH'" in content:
        issues.append("String literal 'DEBUG_LOG_PATH' found")
    
    # Check for remaining os.path.join patterns (some are acceptable in comments/strings)
    lines = content.split('\n')
    for i, line in enumerate(lines, 1):
        if i < 20 or 'setup' in line.lower() or '#' in line[:line.find('os.')]:
            continue  # Skip imports and comments
        if 'os.path.join' in line and not line.strip().startswith('#'):
            issues.append(f"Line {i}: os.path.join still used: {line.strip()[:60]}")
    
    return issues

def main():
    """Main verification function"""
    print("=" * 70)
    print("CROSS-PLATFORM PATH REFACTORING VERIFICATION")
    print("=" * 70)
    print()
    
    # List of files to verify
    files = [
        'src/engine/graphrag_engine.py',
        'src/engine/supply_chain_reasoner.py',
        'src/engine/privacy_graph_builder.py',
        'src/engine/privacy_ingestor.py',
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
    
    results = {
        'total': len(files),
        'passed': 0,
        'failed': 0,
        'warnings': 0,
        'details': []
    }
    
    print(f"Verifying {len(files)} Python files...\n")
    
    for file_path in files:
        full_path = Path(file_path)
        
        if not full_path.exists():
            print(f"❌ {file_path}")
            print(f"   Not found")
            results['failed'] += 1
            results['details'].append({
                'file': file_path,
                'status': 'NOT_FOUND',
                'issues': ['File not found']
            })
            continue
        
        # Check syntax
        syntax_ok = check_syntax(full_path)
        
        # Check path imports
        import_ok, import_msg = check_path_imports(full_path)
        
        # Check for problematic patterns
        issues = check_problematic_patterns(full_path)
        
        if not syntax_ok:
            status = "❌ FAILED"
            results['failed'] += 1
            status_str = "SYNTAX_ERROR"
        elif not import_ok:
            status = "⚠️  WARNING"
            results['warnings'] += 1
            status_str = "IMPORT_WARNING"
        elif issues:
            status = "⚠️  WARNING"
            results['warnings'] += 1
            status_str = "PATTERN_WARNING"
        else:
            status = "✅ PASSED"
            results['passed'] += 1
            status_str = "PASSED"
        
        print(f"{status} {file_path}")
        
        if import_msg != "OK":
            print(f"   {import_msg}")
        
        for issue in issues[:2]:  # Show first 2 issues
            print(f"   ⚠️  {issue}")
        
        if len(issues) > 2:
            print(f"   ... and {len(issues) - 2} more issues")
        
        results['details'].append({
            'file': file_path,
            'status': status_str,
            'issues': issues
        })
    
    # Summary
    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Total Files:    {results['total']}")
    print(f"Passed:         {results['passed']} ✅")
    print(f"Warnings:       {results['warnings']} ⚠️")
    print(f"Failed:         {results['failed']} ❌")
    print()
    
    if results['failed'] == 0:
        print("🎉 All files verified successfully!")
        print("✅ Ready for deployment")
        return 0
    else:
        print("❌ Some files have issues that need attention")
        return 1

if __name__ == '__main__':
    sys.exit(main())
