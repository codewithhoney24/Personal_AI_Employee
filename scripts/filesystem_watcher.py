"""
filesystem_watcher.py - Monitor local file drops

This watcher monitors a "drop folder" for new files. When a file is added,
it creates an action file in /Needs_Action for Qwen to process.

Use cases:
- Drop a document for summarization
- Drop an image for analysis
- Drop a data file for processing
"""

import time
import logging
from pathlib import Path
import hashlib
from datetime import datetime

from base_watcher import BaseWatcher


class FilesystemWatcher(BaseWatcher):
    """
    Watches a folder for new files and creates action files.
    """
    
    def __init__(self, vault_path: str, drop_folder: str = None, check_interval: int = 5):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            drop_folder: Path to folder to watch (default: /Inbox in vault)
            check_interval: Seconds between checks (default: 5 for responsive file drops)
        """
        super().__init__(vault_path, check_interval)
        
        if drop_folder:
            self.drop_folder = Path(drop_folder)
        else:
            self.drop_folder = self.vault_path / 'Inbox'
            
        # Ensure drop folder exists
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track file hashes to detect new/modified files
        self.file_hashes = {}
        self._scan_existing_files()
        
    def _scan_existing_files(self):
        """Scan existing files and store their hashes."""
        try:
            for file_path in self.drop_folder.iterdir():
                if file_path.is_file() and not file_path.name.startswith('.'):
                    file_hash = self._get_file_hash(file_path)
                    self.file_hashes[str(file_path)] = file_hash
                    self.processed_ids.add(str(file_path))
            self.logger.info(f'Scanned {len(self.file_hashes)} existing files')
        except Exception as e:
            self.logger.error(f'Error scanning existing files: {e}')
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of a file."""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.logger.error(f'Error hashing {file_path}: {e}')
            return ''
    
    def check_for_updates(self) -> list:
        """
        Check for new files in the drop folder.
        
        Returns:
            List of new file paths
        """
        new_files = []
        
        try:
            for file_path in self.drop_folder.iterdir():
                if file_path.is_file() and not file_path.name.startswith('.'):
                    # Skip markdown files (they're already action files)
                    if file_path.suffix == '.md':
                        continue
                    
                    file_str = str(file_path)
                    current_hash = self._get_file_hash(file_path)
                    
                    # Check if this is a new file or modified file
                    if file_str not in self.file_hashes:
                        # New file detected
                        new_files.append(file_path)
                        self.file_hashes[file_str] = current_hash
                        self.processed_ids.add(file_str)
                        self.logger.info(f'New file detected: {file_path.name}')
                    
                    elif self.file_hashes[file_str] != current_hash:
                        # File was modified
                        self.logger.info(f'File modified: {file_path.name}')
                        # Remove old entry and add as new
                        self.file_hashes[file_str] = current_hash
                        # Re-process modified file
                        if file_str in self.processed_ids:
                            self.processed_ids.remove(file_str)
                        new_files.append(file_path)
                        self.processed_ids.add(file_str)
                        
        except Exception as e:
            self.logger.error(f'Error checking for updates: {e}')
        
        return new_files
    
    def create_action_file(self, file_path: Path) -> Path:
        """
        Create a .md action file for the dropped file.
        
        Args:
            file_path: Path to the dropped file
            
        Returns:
            Path to created action file
        """
        try:
            # Generate unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            action_filename = f'FILE_{file_path.stem}_{timestamp}.md'
            action_filepath = self.needs_action / action_filename
            
            # Get file info
            file_size = file_path.stat().st_size
            file_type = file_path.suffix.lower()
            
            # Create action file content
            content = f'''---
type: file_drop
original_name: {file_path.name}
original_path: {file_path.absolute()}
size: {file_size}
file_type: {file_type}
received: {datetime.now().isoformat()}
priority: medium
status: pending
---

# File Drop for Processing

## File Information
- **Original Name**: {file_path.name}
- **Size**: {self._format_size(file_size)}
- **Type**: {file_type}
- **Received**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Content Preview
*Add a preview or description of the file content here*

## Suggested Actions
- [ ] Review file content
- [ ] Process/analyze file
- [ ] Take appropriate action
- [ ] Move to /Done when complete

## Notes
*Add any additional context or instructions here*

---
*Created by FilesystemWatcher*
'''
            
            # Write action file
            action_filepath.write_text(content)
            self.logger.info(f'Created action file: {action_filename}')
            
            return action_filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f'{size_bytes:.2f} {unit}'
            size_bytes /= 1024.0
        return f'{size_bytes:.2f} TB'


def main():
    """Run the filesystem watcher."""
    import sys
    
    # Get vault path from command line or use default
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default to AI_Employee_Vault in current directory
        vault_path = 'AI_Employee_Vault'
    
    watcher = FilesystemWatcher(vault_path)
    watcher.run()


if __name__ == '__main__':
    main()
