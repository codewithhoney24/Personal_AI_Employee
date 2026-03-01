"""
base_watcher.py - Template for all watchers

The Watcher layer is your AI Employee's sensory system.
These lightweight Python scripts run continuously, monitoring various inputs
and creating actionable files for Qwen to process.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
import json


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher scripts.
    
    All watchers follow this pattern:
    1. Check for new items (emails, messages, files, etc.)
    2. Create action files in /Needs_Action folder
    3. Run continuously with configurable check interval
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        (self.vault_path / 'Logs').mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Track processed items to avoid duplicates
        self.processed_ids = set()
        self._load_processed_ids()
        
    def _setup_logging(self):
        """Setup logging to file and console."""
        log_file = self.vault_path / 'Logs' / f'watcher_{datetime.now().strftime("%Y%m%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)
        
    def _load_processed_ids(self):
        """Load previously processed item IDs from cache."""
        cache_file = self.vault_path / '.processed_cache.json'
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    self.processed_ids = set(data.get('ids', []))
                    self.logger.info(f'Loaded {len(self.processed_ids)} processed IDs from cache')
            except Exception as e:
                self.logger.warning(f'Could not load cache: {e}')
                self.processed_ids = set()
                
    def _save_processed_ids(self):
        """Save processed item IDs to cache."""
        cache_file = self.vault_path / '.processed_cache.json'
        try:
            with open(cache_file, 'w') as f:
                json.dump({'ids': list(self.processed_ids)}, f)
        except Exception as e:
            self.logger.error(f'Could not save cache: {e}')
    
    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items to process.
        
        Returns:
            List of new items (format depends on watcher type)
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a .md action file in Needs_Action folder.
        
        Args:
            item: Item to process (format depends on watcher type)
            
        Returns:
            Path to created file
        """
        pass
    
    def run(self):
        """
        Main run loop. Continuously checks for updates and creates action files.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        filepath = self.create_action_file(item)
                        self.logger.info(f'Created action file: {filepath.name}')
                    
                    # Save cache periodically
                    self._save_processed_ids()
                    
                except Exception as e:
                    self.logger.error(f'Error processing items: {e}')
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
            self._save_processed_ids()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise


if __name__ == '__main__':
    # This is an abstract class - cannot be run directly
    print('BaseWatcher is an abstract class. Extend it to create a specific watcher.')
    print('Example: GmailWatcher, WhatsAppWatcher, FilesystemWatcher')
