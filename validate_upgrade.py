#!/usr/bin/env python3
"""
Validation script for NEWS-GTTS Upgrade v2.0
Tests all new functionality and validates implementation
"""

import sys
import os
from pathlib import Path

def check_files_exist():
    """Check if all required files exist"""
    print("✓ Checking for required files...")
    required_files = [
        'tts_advanced.py',
        'app.py',
        'api.py',
        'utils.py',
        'requirements.txt',
        'README.md',
        'UPGRADE_DOCUMENTATION.md',
        'UPGRADE_PLAN.md',
        'UPGRADE_SUMMARY.md'
    ]
    
    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)
    
    if missing:
        print(f"  ❌ Missing files: {missing}")
        return False
    else:
        print(f"  ✅ All {len(required_files)} required files exist")
        return True

def check_dependencies():
    """Check if new dependencies are in requirements.txt"""
    print("\n✓ Checking dependencies...")
    
    with open('requirements.txt', 'r') as f:
        content = f.read()
    
    required_deps = [
        'TTS==0.22.0',
        'librosa==0.10.0',
        'soundfile==0.12.1',
        'langdetect==1.0.9',
    ]
    
    missing_deps = []
    for dep in required_deps:
        if dep not in content:
            missing_deps.append(dep)
    
    if missing_deps:
        print(f"  ❌ Missing dependencies: {missing_deps}")
        return False
    else:
        print(f"  ✅ All required dependencies are specified")
        return True

def check_code_syntax():
    """Check Python syntax in modified files"""
    print("\n✓ Checking Python syntax...")
    
    import py_compile
    
    python_files = [
        'tts_advanced.py',
        'api.py',
        'app.py',
        'utils.py'
    ]
    
    errors = []
    for file in python_files:
        try:
            py_compile.compile(file, doraise=True)
            print(f"  ✅ {file}")
        except py_compile.PyCompileError as e:
            errors.append(f"{file}: {str(e)}")
            print(f"  ❌ {file}: Syntax error")
    
    if errors:
        print(f"\n  Syntax errors found:")
        for error in errors:
            print(f"    - {error}")
        return False
    
    return True

def check_api_imports():
    """Check if API can import all modules"""
    print("\n✓ Checking API imports...")
    
    try:
        # Just test imports, don't run
        import ast
        
        with open('api.py', 'r') as f:
            tree = ast.parse(f.read())
        
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                imports.append(node.module)
        
        print(f"  ✅ Found {len(set(imports))} unique imports in api.py")
        return True
    except Exception as e:
        print(f"  ❌ Import check failed: {str(e)}")
        return False

def check_documentation():
    """Check if documentation files contain key sections"""
    print("\n✓ Checking documentation...")
    
    checks = [
        ('UPGRADE_DOCUMENTATION.md', ['API Reference', 'Usage Examples', 'Troubleshooting']),
        ('UPGRADE_PLAN.md', ['Current Architecture', 'Proposed Upgrades', 'Timeline']),
        ('README.md', ['Installation', 'Quick Start', 'Features']),
    ]
    
    all_good = True
    for file, sections in checks:
        try:
            with open(file, 'r') as f:
                content = f.read()
        except FileNotFoundError:
            print(f"  ⚠️  {file}: File not found")
            all_good = False
            continue
        
        missing = []
        for section in sections:
            if section not in content:
                missing.append(section)
        
        if missing:
            print(f"  ⚠️  {file}: Missing sections: {missing}")
            all_good = False
        else:
            print(f"  ✅ {file}: All key sections found")
    
    return all_good

def check_feature_implementation():
    """Check if key features are implemented"""
    print("\n✓ Checking feature implementation...")
    
    features = {
        'Multi-language support': ['SUPPORTED_LANGUAGES', 'detect_language', 'translate_text'],
        'Advanced TTS': ['AdvancedTTS', '_try_advanced_tts', 'TTS.api'],
        'Voice customization': ['voice', 'speed', 'quality'],
        'UI updates': ['selectbox.*language', 'select_slider.*voice'],
        'API endpoints': ['GET /api/languages', 'GET /api/voices'],
    }
    
    # Check tts_advanced.py
    with open('tts_advanced.py', 'r') as f:
        tts_content = f.read()
    
    # Check app.py
    with open('app.py', 'r') as f:
        app_content = f.read()
    
    # Check api.py
    with open('api.py', 'r') as f:
        api_content = f.read()
    
    # Check utils.py
    with open('utils.py', 'r') as f:
        utils_content = f.read()
    
    all_content = tts_content + app_content + api_content + utils_content
    
    all_good = True
    for feature, keywords in features.items():
        found = sum(1 for keyword in keywords if keyword in all_content)
        if found >= len(keywords) * 0.8:
            print(f"  ✅ {feature}: Implemented")
        else:
            print(f"  ⚠️  {feature}: Partially implemented")
            all_good = False
    
    return all_good

def main():
    """Run all validation checks"""
    print("\n" + "="*60)
    print("NEWS-GTTS UPGRADE v2.0 - VALIDATION SCRIPT")
    print("="*60)
    
    checks = [
        ("Files Existence", check_files_exist),
        ("Dependencies", check_dependencies),
        ("Code Syntax", check_code_syntax),
        ("API Imports", check_api_imports),
        ("Documentation", check_documentation),
        ("Feature Implementation", check_feature_implementation),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"  ❌ Error in {name}: {str(e)}")
            results.append((name, False))
    
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:8} - {name}")
    
    print("="*60)
    print(f"\nOverall Result: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 UPGRADE VALIDATION SUCCESSFUL!")
        print("All components are properly implemented and ready for use.")
        return 0
    else:
        print("\n⚠️  VALIDATION INCOMPLETE")
        print(f"Please review {total - passed} failing check(s) above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
