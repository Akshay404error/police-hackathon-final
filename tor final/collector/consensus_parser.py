"""
KANDARI - TOR Consensus Parser
Parse TOR consensus documents and extract relay information
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from stem.descriptor.router_status_entry import RouterStatusEntryV3

logger = logging.getLogger(__name__)


class ConsensusParser:
    """
    Parser for TOR consensus documents.
    
    Extracts relay information including fingerprint, IP, flags, bandwidth, etc.
    """
    
    def __init__(self):
        """Initialize consensus parser."""
        self.relay_count = 0
        logger.info("Consensus parser initialized")
    
    def parse(self, consensus) -> List[Dict[str, Any]]:
        """
        Parse consensus document and extract relay information.
        
        Args:
            consensus: Consensus document from STEM
            
        Returns:
            List of relay information dictionaries
        """
        relays = []
        
        try:
            # Iterate through router status entries in consensus
            for router in consensus:
                relay_info = self._extract_relay_info(router)
                
                if relay_info:
                    relays.append(relay_info)
                    self.relay_count += 1
            
            logger.info(f"Parsed {len(relays)} relays from consensus")
            
        except Exception as e:
            logger.error(f"Error parsing consensus: {e}", exc_info=True)
        
        return relays
    
    def _extract_relay_info(self, router: RouterStatusEntryV3) -> Optional[Dict[str, Any]]:
        """
        Extract information from a single router status entry.
        
        Args:
            router: Router status entry from consensus
            
        Returns:
            Dictionary of relay information
        """
        try:
            # Determine relay role based on flags
            role = self._determine_role(router.flags)
            
            relay_info = {
                # Basic identification
                'fingerprint': router.fingerprint,
                'nickname': router.nickname,
                'address': router.address,
                'or_port': router.or_port,
                'dir_port': router.dir_port,
                
                # Role and capabilities
                'role': role,
                'flags': list(router.flags) if router.flags else [],
                'is_exit': 'Exit' in router.flags if router.flags else False,
                'is_guard': 'Guard' in router.flags if router.flags else False,
                'is_stable': 'Stable' in router.flags if router.flags else False,
                'is_fast': 'Fast' in router.flags if router.flags else False,
                'is_running': 'Running' in router.flags if router.flags else False,
                'is_valid': 'Valid' in router.flags if router.flags else False,
                
                # Bandwidth information
                'bandwidth': router.bandwidth if hasattr(router, 'bandwidth') else None,
                'measured': router.measured if hasattr(router, 'measured') else None,
                
                # Version and timing
                'version': str(router.version) if hasattr(router, 'version') and router.version else None,
                'published': router.published if hasattr(router, 'published') else None,
                
                # Consensus metadata
                'consensus_weight': router.consensus_weight if hasattr(router, 'consensus_weight') else None,
                
                # Timestamp
                'parsed_at': datetime.now(),
                'source': 'consensus'
            }
            
            return relay_info
            
        except Exception as e:
            logger.error(f"Error extracting relay info: {e}")
            return None
    
    def _determine_role(self, flags: Optional[set]) -> str:
        """
        Determine relay role based on flags.
        
        Args:
            flags: Set of relay flags
            
        Returns:
            Role string: 'Exit', 'Guard', 'Middle', or 'Unknown'
        """
        if not flags:
            return 'Unknown'
        
        # Priority: Exit > Guard > Middle
        if 'Exit' in flags:
            return 'Exit'
        elif 'Guard' in flags:
            return 'Guard'
        elif 'Running' in flags and 'Valid' in flags:
            return 'Middle'
        else:
            return 'Unknown'
    
    def get_statistics(self) -> Dict[str, int]:
        """
        Get parsing statistics.
        
        Returns:
            Dictionary of statistics
        """
        return {
            'total_relays_parsed': self.relay_count
        }
