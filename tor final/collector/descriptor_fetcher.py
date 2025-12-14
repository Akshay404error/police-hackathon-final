"""
KANDARI - TOR Descriptor Fetcher
Fetch detailed relay descriptors from TOR directory authorities
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import time

from stem.descriptor.remote import DescriptorDownloader
from stem.descriptor.server_descriptor import ServerDescriptor
import geoip2.database
import geoip2.errors

logger = logging.getLogger(__name__)


class DescriptorFetcher:
    """
    Fetcher for detailed TOR relay descriptors.
    
    Downloads server descriptors and extracts detailed relay information
    including bandwidth, uptime, country, contact info, etc.
    """
    
    def __init__(self, geoip_db_path: Optional[str] = None):
        """
        Initialize descriptor fetcher.
        
        Args:
            geoip_db_path: Path to GeoIP database (optional)
        """
        self.geoip_reader = None
        self.descriptor_count = 0
        
        # Try to initialize GeoIP reader
        if geoip_db_path:
            try:
                self.geoip_reader = geoip2.database.Reader(geoip_db_path)
                logger.info(f"GeoIP database loaded from {geoip_db_path}")
            except Exception as e:
                logger.warning(f"Could not load GeoIP database: {e}")
        
        logger.info("Descriptor fetcher initialized")
    
    def fetch(self, fingerprints: List[str], timeout: int = 30) -> List[Dict[str, Any]]:
        """
        Fetch descriptors for given relay fingerprints.
        
        Args:
            fingerprints: List of relay fingerprints
            timeout: Request timeout in seconds
            
        Returns:
            List of detailed relay information dictionaries
        """
        descriptors = []
        
        try:
            logger.info(f"Fetching descriptors for {len(fingerprints)} relays...")
            
            # Download descriptors using STEM
            downloader = DescriptorDownloader(timeout=timeout)
            
            # Fetch server descriptors
            query = downloader.get_server_descriptors(fingerprints)
            
            # Process each descriptor
            for descriptor in query:
                relay_info = self._extract_descriptor_info(descriptor)
                
                if relay_info:
                    descriptors.append(relay_info)
                    self.descriptor_count += 1
            
            logger.info(f"Successfully fetched {len(descriptors)} descriptors")
            
        except Exception as e:
            logger.error(f"Error fetching descriptors: {e}", exc_info=True)
        
        return descriptors
    
    def _extract_descriptor_info(self, descriptor: ServerDescriptor) -> Optional[Dict[str, Any]]:
        """
        Extract detailed information from server descriptor.
        
        Args:
            descriptor: Server descriptor from STEM
            
        Returns:
            Dictionary of detailed relay information
        """
        try:
            # Get country from GeoIP if available
            country = self._get_country(descriptor.address)
            
            # Calculate uptime percentage (if available)
            uptime_pct = self._calculate_uptime(descriptor)
            
            relay_info = {
                # Identification
                'fingerprint': descriptor.fingerprint,
                'nickname': descriptor.nickname,
                'address': descriptor.address,
                'or_port': descriptor.or_port,
                'dir_port': descriptor.dir_port,
                
                # Geographic information
                'country': country,
                'country_code': country,
                
                # Bandwidth details
                'bandwidth_rate': descriptor.average_bandwidth,
                'bandwidth_burst': descriptor.burst_bandwidth,
                'observed_bandwidth': descriptor.observed_bandwidth,
                
                # Platform and version
                'platform': descriptor.platform if hasattr(descriptor, 'platform') else None,
                'tor_version': str(descriptor.tor_version) if hasattr(descriptor, 'tor_version') and descriptor.tor_version else None,
                'operating_system': descriptor.operating_system if hasattr(descriptor, 'operating_system') else None,
                
                # Contact and policy
                'contact': descriptor.contact if hasattr(descriptor, 'contact') else None,
                'exit_policy': str(descriptor.exit_policy) if hasattr(descriptor, 'exit_policy') else None,
                'exit_policy_summary': self._summarize_exit_policy(descriptor),
                
                # Timing information
                'published': descriptor.published,
                'uptime': descriptor.uptime if hasattr(descriptor, 'uptime') else None,
                'uptime_percentage': uptime_pct,
                
                # Family and relationships
                'family': list(descriptor.family) if hasattr(descriptor, 'family') and descriptor.family else [],
                'family_size': len(descriptor.family) if hasattr(descriptor, 'family') and descriptor.family else 0,
                
                # Additional metadata
                'hibernating': descriptor.hibernating if hasattr(descriptor, 'hibernating') else False,
                'allow_single_hop_exits': descriptor.allow_single_hop_exits if hasattr(descriptor, 'allow_single_hop_exits') else False,
                
                # Timestamp
                'fetched_at': datetime.now(),
                'source': 'descriptor'
            }
            
            return relay_info
            
        except Exception as e:
            logger.error(f"Error extracting descriptor info: {e}")
            return None
    
    def _get_country(self, ip_address: str) -> Optional[str]:
        """
        Get country code from IP address using GeoIP.
        
        Args:
            ip_address: IP address
            
        Returns:
            Country code or None
        """
        if not self.geoip_reader:
            return None
        
        try:
            response = self.geoip_reader.city(ip_address)
            return response.country.iso_code
        except geoip2.errors.AddressNotFoundError:
            return None
        except Exception as e:
            logger.debug(f"GeoIP lookup failed for {ip_address}: {e}")
            return None
    
    def _calculate_uptime(self, descriptor: ServerDescriptor) -> Optional[float]:
        """
        Calculate uptime percentage.
        
        Args:
            descriptor: Server descriptor
            
        Returns:
            Uptime percentage or None
        """
        if not hasattr(descriptor, 'uptime') or descriptor.uptime is None:
            return None
        
        try:
            # Uptime is in seconds, calculate percentage based on 30 days
            thirty_days_seconds = 30 * 24 * 60 * 60
            uptime_pct = min((descriptor.uptime / thirty_days_seconds) * 100, 100.0)
            return round(uptime_pct, 2)
        except Exception:
            return None
    
    def _summarize_exit_policy(self, descriptor: ServerDescriptor) -> Optional[str]:
        """
        Create a summary of exit policy.
        
        Args:
            descriptor: Server descriptor
            
        Returns:
            Exit policy summary string
        """
        if not hasattr(descriptor, 'exit_policy') or not descriptor.exit_policy:
            return None
        
        try:
            # Check if it's a default exit policy
            if descriptor.exit_policy.is_exiting_allowed():
                return "Allows exits"
            else:
                return "No exits allowed"
        except Exception:
            return "Unknown"
    
    def get_statistics(self) -> Dict[str, int]:
        """
        Get fetching statistics.
        
        Returns:
            Dictionary of statistics
        """
        return {
            'total_descriptors_fetched': self.descriptor_count,
            'geoip_enabled': self.geoip_reader is not None
        }
    
    def __del__(self):
        """Cleanup GeoIP reader."""
        if self.geoip_reader:
            try:
                self.geoip_reader.close()
            except Exception:
                pass
