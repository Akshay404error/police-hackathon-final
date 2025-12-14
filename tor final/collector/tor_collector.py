"""
KANDARI - TOR Data Collector
Main orchestrator for collecting TOR network data using STEM library
"""

import time
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from stem import Signal
from stem.control import Controller
from stem.descriptor.remote import DescriptorDownloader
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from utils.logger import setup_logger
from utils.config import load_config
from collector.consensus_parser import ConsensusParser
from collector.descriptor_fetcher import DescriptorFetcher
from database.repositories import RelayRepository

logger = setup_logger(__name__)


class TORCollector:
    """
    Main TOR data collection orchestrator.
    
    Fetches live TOR consensus and relay descriptor data using STEM library,
    with scheduled updates and fault tolerance.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize TOR collector.
        
        Args:
            config_path: Path to configuration file (optional)
        """
        self.config = load_config(config_path)
        self.consensus_parser = ConsensusParser()
        self.descriptor_fetcher = DescriptorFetcher()
        self.relay_repository = RelayRepository()
        
        # Scheduler for periodic updates
        self.scheduler = BackgroundScheduler()
        self.is_running = False
        
        # Collection statistics
        self.stats = {
            'total_collections': 0,
            'successful_collections': 0,
            'failed_collections': 0,
            'last_collection_time': None,
            'total_relays_collected': 0
        }
        
        logger.info("TOR Collector initialized")
    
    def collect_consensus(self) -> Optional[List[Dict[str, Any]]]:
        """
        Fetch and parse TOR consensus document.
        
        Returns:
            List of relay information dictionaries, or None if failed
        """
        try:
            logger.info("Fetching TOR consensus document...")
            
            # Download consensus using STEM
            downloader = DescriptorDownloader(
                timeout=self.config.get('tor', {}).get('request_timeout', 30)
            )
            
            consensus = downloader.get_consensus()
            
            if not consensus:
                logger.warning("No consensus document received")
                return None
            
            # Parse consensus
            relays = self.consensus_parser.parse(consensus)
            
            logger.info(f"Successfully parsed {len(relays)} relays from consensus")
            return relays
            
        except Exception as e:
            logger.error(f"Error fetching consensus: {e}", exc_info=True)
            return None
    
    def collect_descriptors(self, fingerprints: List[str]) -> Optional[List[Dict[str, Any]]]:
        """
        Fetch detailed relay descriptors for given fingerprints.
        
        Args:
            fingerprints: List of relay fingerprints
            
        Returns:
            List of detailed relay information, or None if failed
        """
        try:
            logger.info(f"Fetching descriptors for {len(fingerprints)} relays...")
            
            # Fetch descriptors in batches to avoid overwhelming the network
            batch_size = self.config.get('tor', {}).get('batch_size', 100)
            all_descriptors = []
            
            for i in range(0, len(fingerprints), batch_size):
                batch = fingerprints[i:i + batch_size]
                descriptors = self.descriptor_fetcher.fetch(batch)
                
                if descriptors:
                    all_descriptors.extend(descriptors)
                
                # Small delay between batches
                if i + batch_size < len(fingerprints):
                    time.sleep(1)
            
            logger.info(f"Successfully fetched {len(all_descriptors)} descriptors")
            return all_descriptors
            
        except Exception as e:
            logger.error(f"Error fetching descriptors: {e}", exc_info=True)
            return None
    
    def collect_and_store(self) -> bool:
        """
        Main collection workflow: fetch consensus, descriptors, and store to database.
        
        Returns:
            True if collection was successful, False otherwise
        """
        collection_start = time.time()
        self.stats['total_collections'] += 1
        
        try:
            logger.info("=" * 80)
            logger.info("Starting TOR data collection cycle")
            logger.info("=" * 80)
            
            # Step 1: Fetch consensus
            relays = self.collect_consensus()
            
            if not relays:
                logger.error("Failed to fetch consensus, aborting collection")
                self.stats['failed_collections'] += 1
                return False
            
            # Step 2: Extract fingerprints for descriptor fetching
            fingerprints = [relay['fingerprint'] for relay in relays if 'fingerprint' in relay]
            
            # Step 3: Fetch detailed descriptors
            descriptors = self.collect_descriptors(fingerprints)
            
            # Step 4: Merge consensus and descriptor data
            merged_data = self._merge_relay_data(relays, descriptors or [])
            
            # Step 5: Store to database
            stored_count = self.relay_repository.bulk_insert(merged_data)
            
            # Update statistics
            self.stats['successful_collections'] += 1
            self.stats['last_collection_time'] = datetime.now()
            self.stats['total_relays_collected'] += stored_count
            
            collection_time = time.time() - collection_start
            
            logger.info("=" * 80)
            logger.info(f"Collection completed successfully in {collection_time:.2f}s")
            logger.info(f"Relays collected: {len(relays)}")
            logger.info(f"Descriptors fetched: {len(descriptors) if descriptors else 0}")
            logger.info(f"Records stored: {stored_count}")
            logger.info("=" * 80)
            
            return True
            
        except Exception as e:
            logger.error(f"Error in collection cycle: {e}", exc_info=True)
            self.stats['failed_collections'] += 1
            return False
    
    def _merge_relay_data(
        self, 
        consensus_relays: List[Dict[str, Any]], 
        descriptors: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Merge consensus and descriptor data for each relay.
        
        Args:
            consensus_relays: Relay data from consensus
            descriptors: Detailed descriptor data
            
        Returns:
            Merged relay data
        """
        # Create lookup dictionary for descriptors
        descriptor_map = {
            desc['fingerprint']: desc 
            for desc in descriptors 
            if 'fingerprint' in desc
        }
        
        merged = []
        for relay in consensus_relays:
            fingerprint = relay.get('fingerprint')
            
            if fingerprint and fingerprint in descriptor_map:
                # Merge consensus and descriptor data
                merged_relay = {**relay, **descriptor_map[fingerprint]}
            else:
                # Use consensus data only
                merged_relay = relay
            
            # Add collection timestamp
            merged_relay['collected_at'] = datetime.now()
            
            merged.append(merged_relay)
        
        return merged
    
    def start_scheduled_collection(self, interval_seconds: Optional[int] = None):
        """
        Start scheduled data collection.
        
        Args:
            interval_seconds: Collection interval in seconds (default from config)
        """
        if self.is_running:
            logger.warning("Collector is already running")
            return
        
        interval = interval_seconds or self.config.get('tor', {}).get('consensus_update_interval', 3600)
        
        logger.info(f"Starting scheduled collection every {interval} seconds")
        
        # Add job to scheduler
        self.scheduler.add_job(
            func=self.collect_and_store,
            trigger=IntervalTrigger(seconds=interval),
            id='tor_collection',
            name='TOR Data Collection',
            replace_existing=True,
            max_instances=1  # Prevent overlapping collections
        )
        
        # Run initial collection immediately
        logger.info("Running initial collection...")
        self.collect_and_store()
        
        # Start scheduler
        self.scheduler.start()
        self.is_running = True
        
        logger.info("Scheduled collection started successfully")
    
    def stop_scheduled_collection(self):
        """Stop scheduled data collection."""
        if not self.is_running:
            logger.warning("Collector is not running")
            return
        
        logger.info("Stopping scheduled collection...")
        self.scheduler.shutdown(wait=True)
        self.is_running = False
        logger.info("Scheduled collection stopped")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get collection statistics.
        
        Returns:
            Dictionary of statistics
        """
        return {
            **self.stats,
            'is_running': self.is_running,
            'success_rate': (
                self.stats['successful_collections'] / self.stats['total_collections'] * 100
                if self.stats['total_collections'] > 0 else 0
            )
        }
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.is_running:
            self.stop_scheduled_collection()


def main():
    """Main entry point for standalone execution."""
    import argparse
    
    parser = argparse.ArgumentParser(description='KANDARI TOR Data Collector')
    parser.add_argument(
        '--interval',
        type=int,
        default=3600,
        help='Collection interval in seconds (default: 3600)'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='Run collection once and exit'
    )
    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file'
    )
    
    args = parser.parse_args()
    
    # Initialize collector
    collector = TORCollector(config_path=args.config)
    
    if args.once:
        # Run once and exit
        logger.info("Running single collection cycle...")
        success = collector.collect_and_store()
        sys.exit(0 if success else 1)
    else:
        # Run continuously
        logger.info("Starting continuous collection...")
        collector.start_scheduled_collection(interval_seconds=args.interval)
        
        try:
            # Keep running
            while True:
                time.sleep(60)
                
                # Print statistics every minute
                stats = collector.get_statistics()
                logger.info(f"Stats: {stats['successful_collections']}/{stats['total_collections']} successful, "
                          f"{stats['total_relays_collected']} total relays")
                
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
            collector.stop_scheduled_collection()
            logger.info("Collector stopped gracefully")


if __name__ == '__main__':
    main()
