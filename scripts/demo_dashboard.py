"""
demo_dashboard.py - Live demonstration of dashboard auto-update

This script shows how the Dashboard automatically updates when tasks are processed.
"""

import time
import sys
from pathlib import Path

# Add scripts folder to path
sys.path.insert(0, str(Path(__file__).parent / 'scripts'))

from orchestrator import Orchestrator


def print_dashboard(vault_path):
    """Print current dashboard stats."""
    dashboard = vault_path / 'Dashboard.md'
    if dashboard.exists():
        content = dashboard.read_text()
        # Extract stats table
        in_stats = False
        for line in content.split('\n'):
            if '| Metric' in line:
                in_stats = True
            if in_stats:
                print(line)
                if 'Completed Today' in line:
                    break
        print()


def main():
    vault_path = Path('AI_Employee_Vault').absolute()
    
    print('=' * 60)
    print('AI Employee - Dashboard Auto-Update Demo')
    print('=' * 60)
    print()
    
    # Create orchestrator
    orchestrator = Orchestrator(str(vault_path), check_interval=2)
    
    print('[INITIAL] Dashboard before processing:')
    print_dashboard(vault_path)
    
    # Create a test action file
    needs_action = vault_path / 'Needs_Action'
    test_file = needs_action / f'DEMO_test_{int(time.time())}.md'
    
    print(f'[STEP 1] Creating test action file: {test_file.name}')
    test_file.write_text('''---
type: demo_task
priority: medium
status: pending
---

# Demo Task

This is a demonstration task to show dashboard auto-update.

## Actions
- [ ] Test the system
- [ ] Verify dashboard updates
''')
    print(f'        [OK] File created in Needs_Action/')
    print()
    
    # Run one iteration
    print('[STEP 2] Running orchestrator for one cycle...')
    new_actions = orchestrator.check_needs_action()
    print(f'        Found {len(new_actions)} new action file(s)')
    
    for action_file in new_actions:
        orchestrator.process_action_file(action_file)
        print(f'        [OK] Processed: {action_file.name}')
    
    print()
    
    # Update dashboard
    print('[STEP 3] Updating dashboard...')
    orchestrator.update_dashboard()
    print('        [OK] Dashboard updated')
    print()
    
    # Show updated dashboard
    print('[RESULT] Dashboard after processing:')
    print_dashboard(vault_path)
    
    # Show activity log
    print('[ACTIVITY LOG]')
    logs_folder = vault_path / 'Logs'
    today_log = logs_folder / f'{time.strftime("%Y-%m-%d")}.json'
    if today_log.exists():
        import json
        logs = json.loads(today_log.read_text())
        print(f'        Today\'s actions: {len(logs)}')
        for log in logs[-3:]:  # Last 3 actions
            print(f'        - {log["timestamp"]}: {log["action_type"]} ({log["source"]})')
    
    print()
    print('=' * 60)
    print('Demo Complete!')
    print('=' * 60)
    print()
    print('The Dashboard automatically updates when:')
    print('  1. Orchestrator starts (initial counts)')
    print('  2. New tasks are processed')
    print('  3. Approved actions are executed')
    print('  4. Every loop cycle (keeps counts current)')
    print()


if __name__ == '__main__':
    main()
