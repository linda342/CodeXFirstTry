import re
from urllib.parse import urlparse, parse_qs
from typing import Optional, Tuple

class HGStockLinkParser:
    """Utility class to parse HG Stock admin links and extract resource information"""
    
    # URL patterns
    ADMIN_LINK_PATTERN = re.compile(
        r'https://stock-admin\.hgmedia\.(dev|app)/admin/resource/detail/'
        r'([a-f0-9\-]+)/'  # GUID
        r'(image|audio|video)/'  # Media type
        r'grid/'
        r'([a-f0-9\-]+)/'  # Resource ID
        r'(\d+)'  # Index
    )
    
    # Media type mapping
    MEDIA_TYPE_MAPPING = {
        'image': 0,
        'audio': 1,
        'video': 2
    }
    
    # Resource code prefixes
    RESOURCE_PREFIXES = {
        0: 'HGFI',  # Image
        1: 'HGFA',  # Audio
        2: 'HGFV'   # Video
    }
    
    @classmethod
    def extract_resource_info(cls, stock_link: str) -> Optional[dict]:
        """
        Extract resource information from HG Stock admin link
        
        Args:
            stock_link: HG Stock admin URL
            
        Returns:
            Dict containing resource info or None if parsing fails
        """
        match = cls.ADMIN_LINK_PATTERN.match(stock_link.strip())
        
        if not match:
            return None
        
        environment, guid, media_type_str, resource_id, index = match.groups()
        
        return {
            'environment': environment,
            'guid': guid,
            'media_type': cls.MEDIA_TYPE_MAPPING.get(media_type_str),
            'media_type_str': media_type_str,
            'resource_id': resource_id,
            'index': int(index),
            'full_url': stock_link
        }
    
    @classmethod
    def guess_resource_code_from_link(cls, stock_link: str) -> Optional[str]:
        """
        Try to guess resource code from admin link structure
        
        Note: This is a best-effort approach since we don't have direct mapping
        between admin link resource_id and the actual resource code (HGFI/HGFA/HGFV)
        """
        info = cls.extract_resource_info(stock_link)
        if not info:
            return None
        
        # This is a guess - the actual resource code might be different
        # We'd need to search through Stock API to find the exact match
        media_type = info['media_type']
        resource_id = info['resource_id'].replace('-', '').upper()
        prefix = cls.RESOURCE_PREFIXES.get(media_type, 'HGFI')
        
        # This is hypothetical - actual format might differ
        return f"{prefix}{resource_id}"
    
    @classmethod
    def validate_stock_link(cls, stock_link: str) -> bool:
        """
        Validate if the provided link is a valid HG Stock admin link
        
        Args:
            stock_link: URL to validate
            
        Returns:
            True if valid, False otherwise
        """
        return cls.ADMIN_LINK_PATTERN.match(stock_link.strip()) is not None
    
    @classmethod
    def extract_search_criteria(cls, stock_link: str) -> Optional[dict]:
        """
        Extract search criteria that can be used with Stock API
        to find the actual resource code
        
        Args:
            stock_link: HG Stock admin URL
            
        Returns:
            Dict with search criteria for Stock API
        """
        info = cls.extract_resource_info(stock_link)
        if not info:
            return None
        
        return {
            'media_types': [info['media_type']] if info['media_type'] is not None else [0, 1, 2],
            'admin_link_pattern': stock_link,
            'resource_id': info['resource_id']
        }

# Convenience functions
def parse_stock_link(stock_link: str) -> Optional[dict]:
    """Parse HG Stock admin link - convenience function"""
    return HGStockLinkParser.extract_resource_info(stock_link)

def validate_stock_link(stock_link: str) -> bool:
    """Validate HG Stock admin link - convenience function"""
    return HGStockLinkParser.validate_stock_link(stock_link)

def get_search_criteria(stock_link: str) -> Optional[dict]:
    """Get search criteria from stock link - convenience function"""
    return HGStockLinkParser.extract_search_criteria(stock_link)