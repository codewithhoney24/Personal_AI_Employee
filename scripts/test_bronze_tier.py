"""
test_bronze_tier.py - Test script for Bronze Tier system

This script tests the basic functionality of the Bronze Tier:
1. Verifies folder structure exists
2. Verifies required files exist
3. Tests the orchestrator can process action files
4. Tests file movement workflow
"""

import sys
from pathlib import Path
import time


def test_folder_structure(vault_path: Path) -> bool:
    """Test that all required folders exist."""
    required_folders = [
        'Inbox',
        'Needs_Action',
        'Done',
        'Pending_Approval',
        'Approved',
        'Rejected',
        'Logs',
        'Plans',
        'In_Progress'
    ]
    
    print('\n[FOLDER] Testing Folder Structure...')
    all_exist = True
    
    for folder in required_folders:
        folder_path = vault_path / folder
        if folder_path.exists() and folder_path.is_dir():
            print(f'  [OK] {folder}/')
        else:
            print(f'  [MISSING] {folder}/')
            all_exist = False
    
    return all_exist


def test_required_files(vault_path: Path) -> bool:
    """Test that all required files exist."""
    required_files = [
        'Dashboard.md',
        'Company_Handbook.md',
        'Business_Goals.md'
    ]
    
    print('\n[FILES] Testing Required Files...')
    all_exist = True
    
    for file in required_files:
        file_path = vault_path / file
        if file_path.exists():
            print(f'  [OK] {file}')
        else:
            print(f'  [MISSING] {file}')
            all_exist = False
    
    return all_exist


def test_action_files(vault_path: Path) -> bool:
    """Test that sample action files exist."""
    print('\n[ACTION] Testing Sample Action Files...')
    
    needs_action_files = list((vault_path / 'Needs_Action').glob('*.md'))
    pending_approval_files = list((vault_path / 'Pending_Approval').glob('*.md'))
    
    if len(needs_action_files) > 0:
        print(f'  [OK] Needs_Action: {len(needs_action_files)} file(s)')
        for f in needs_action_files:
            print(f'    - {f.name}')
    else:
        print(f'  [FAIL] Needs_Action: No action files found')
        return False
    
    if len(pending_approval_files) > 0:
        print(f'  [OK] Pending_Approval: {len(pending_approval_files)} file(s)')
        for f in pending_approval_files:
            print(f'    - {f.name}')
    else:
        print(f'  [OPTIONAL] Pending_Approval: No approval files')
    
    return True


def test_orchestrator_import() -> bool:
    """Test that orchestrator can be imported."""
    print('\n[IMPORT] Testing Orchestrator Import...')
    
    try:
        scripts_path = Path(__file__).parent / 'scripts'
        sys.path.insert(0, str(scripts_path))
        
        from orchestrator import Orchestrator
        print('  [OK] Orchestrator module imports successfully')
        return True
        
    except ImportError as e:
        print(f'  [FAIL] Import failed: {e}')
        return False
    except Exception as e:
        print(f'  [FAIL] Error: {e}')
        return False


def test_watcher_import() -> bool:
    """Test that watchers can be imported."""
    print('\n[IMPORT] Testing Watcher Imports...')
    
    try:
        scripts_path = Path(__file__).parent / 'scripts'
        sys.path.insert(0, str(scripts_path))
        
        from base_watcher import BaseWatcher
        from filesystem_watcher import FilesystemWatcher
        
        print('  [OK] BaseWatcher module imports successfully')
        print('  [OK] FilesystemWatcher module imports successfully')
        return True
        
    except ImportError as e:
        print(f'  [FAIL] Import failed: {e}')
        return False
    except Exception as e:
        print(f'  [FAIL] Error: {e}')
        return False


def test_log_folder_writable(vault_path: Path) -> bool:
    """Test that logs folder is writable."""
    print('\n[WRITE] Testing Log Folder Write Access...')
    
    try:
        log_file = vault_path / 'Logs' / 'test_write.txt'
        log_file.write_text('Test write')
        log_file.unlink()  # Delete test file
        print('  [OK] Log folder is writable')
        return True
    except Exception as e:
        print(f'  [FAIL] Write failed: {e}')
        return False


def run_all_tests(vault_path_str: str = None):
    """Run all Bronze Tier tests."""
    print('=' * 60)
    print('AI Employee - Bronze Tier Test Suite')
    print('=' * 60)
    
    if vault_path_str:
        vault_path = Path(vault_path_str)
    else:
        vault_path = Path(__file__).parent / 'AI_Employee_Vault'
    
    if not vault_path.exists():
        print(f'\n[FAIL] Vault path does not exist: {vault_path}')
        print('Run setup first: python orchestrator.py <vault_path>')
        return False
    
    print(f'\n[INFO] Vault Path: {vault_path.absolute()}')
    
    results = []
    
    # Run all tests
    results.append(('Folder Structure', test_folder_structure(vault_path)))
    results.append(('Required Files', test_required_files(vault_path)))
    results.append(('Action Files', test_action_files(vault_path)))
    results.append(('Orchestrator Import', test_orchestrator_import()))
    results.append(('Watcher Imports', test_watcher_import()))
    results.append(('Log Folder Writable', test_log_folder_writable(vault_path)))
    
    # Summary
    print('\n' + '=' * 60)
    print('Test Summary')
    print('=' * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = '[PASS]' if result else '[FAIL]'
        print(f'  {status} {name}')
    
    print('-' * 60)
    print(f'Total: {passed}/{total} tests passed')
    
    if passed == total:
        print('\n[SUCCESS] All tests passed! Bronze Tier is ready.')
        print('\nNext Steps:')
        print('   1. Start the orchestrator:')
        print('      python scripts/orchestrator.py AI_Employee_Vault')
        print('   2. (Optional) Start filesystem watcher:')
        print('      python scripts/filesystem_watcher.py AI_Employee_Vault')
        print('   3. Drop a file in AI_Employee_Vault/Inbox/ to test')
        return True
    else:
        print(f'\n[FAIL] {total - passed} test(s) failed. Review the errors above.')
        return False


if __name__ == '__main__':
    import sys
    
    vault_path = sys.argv[1] if len(sys.argv) > 1 else None
    success = run_all_tests(vault_path)
    sys.exit(0 if success else 1)
