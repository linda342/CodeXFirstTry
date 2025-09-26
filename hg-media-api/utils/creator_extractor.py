# File: utils/creator_extractor.py

import re
from typing import Optional

def extract_creator_from_title(title: str) -> Optional[str]:
    """
    Extract creator email from resource title
    
    Pattern: "creatorname-date-..." -> "creatorname@hgmedia.vn"
    
    Args:
        title: Resource title from editing system
        
    Returns:
        Creator email or None if cannot extract
    """
    if not title:
        return None
    
    try:
        # Pattern: extract text before first dash
        # "thaonp-4-9-2025_..." -> "thaonp"
        match = re.match(r'^([a-zA-Z0-9_]+)-', title)
        
        if match:
            creator_name = match.group(1).lower()
            # Validate creator name (basic validation)
            if len(creator_name) >= 2 and creator_name.isalnum():
                return f"{creator_name}@hgmedia.vn"
        
        return None
        
    except Exception as e:
        print(f"Error extracting creator from title '{title}': {e}")
        return None

def extract_date_from_title(title: str) -> Optional[str]:
    """
    Extract date from resource title if available
    
    Pattern: "name-4-9-2025_..." -> "2025-09-04"
    """
    if not title:
        return None
        
    try:
        # Pattern: name-day-month-year
        match = re.search(r'-(\d{1,2})-(\d{1,2})-(\d{4})_', title)
        
        if match:
            day, month, year = match.groups()
            return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            
        return None
        
    except Exception as e:
        print(f"Error extracting date from title '{title}': {e}")
        return None

# Test cases
if __name__ == "__main__":
    test_titles = [
        "thaonp-4-9-2025_HGFV929EBDAD398D4C8A9674D2AE1DB5BC88_c891b287.mp4",
        "anhpm-15-8-2025_HGFI123456789_test.jpg",
        "creator123-1-1-2024_resource.mp3",
        "invalid_title_no_dash.mp4",
        "HGFA1C6C876C7446425F8F43EFF6F299C3F6.mp3"  # No creator
    ]
    
    for title in test_titles:
        creator = extract_creator_from_title(title)
        date = extract_date_from_title(title)
        print(f"Title: {title}")
        print(f"Creator: {creator}")
        print(f"Date: {date}")
        print("---")