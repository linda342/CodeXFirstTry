import httpx
import logging
from typing import List, Optional, Dict, Any

from config.settings import settings

logger = logging.getLogger(__name__)

class YouTubeService:
    """Service for getting YouTube info from vanhanh-api"""
    
    def __init__(self):
        self.base_url = "https://vanhanh-api.hgmedia.dev"
    
    async def get_youtube_info_by_editing_code(self, editing_code: str):
        """
        Get YouTube video info for a specific editing code (MBT)
        
        Args:
            editing_code: The editing code (MBT) to get YouTube info for
            
        Returns:
            Response dict with video info or empty if not found
        """
        url = f"{self.base_url}/api/v1/videos/mbt/{editing_code}"
        
        async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
            try:
                logger.info(f"Getting YouTube info for editing code: {editing_code}")
                response = await client.get(url)
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"YouTube API response: status={data.get('status')}, count={data.get('count')}")
                
                if data.get('status') == 'success' and data.get('count', 0) > 0:
                    video_data = data['videos'][0]  # Only 1 video per editing code
                    
                    # Map API response to our expected format
                    youtube_info = {
                        "editing_code": editing_code,
                        "channel_name": video_data['channel_name'],
                        "video_title": video_data['title'],  # API field name
                        "youtube_id": video_data['video_id'],  # API field name
                        "youtube_url": video_data['video_url'],  # API field name
                        "view_count": video_data['view_count'],
                        "like_count": video_data['like_count'],
                        "dislike_count": video_data['dislike_count'],
                        "comment_count": video_data['comment_count'],
                        "created_at": video_data['created_at'],
                        "thumbnail_url": f"https://img.youtube.com/vi/{video_data['video_id']}/maxresdefault.jpg"
                    }
                    
                    return {
                        "success": True,
                        "message": "YouTube video information retrieved successfully",
                        "data": youtube_info
                    }
                else:
                    # Count = 0 or status != success
                    logger.info(f"No YouTube video found for editing code: {editing_code}")
                    return {
                        "success": False,
                        "message": f"No YouTube video found for editing code {editing_code}",
                        "data": None
                    }
                
            except httpx.HTTPError as e:
                logger.error(f"YouTube API request failed for {editing_code}: {e}")
                return {
                    "success": False,
                    "message": "Failed to fetch YouTube information",
                    "error": str(e)
                }
            except Exception as e:
                logger.error(f"Unexpected error getting YouTube info for {editing_code}: {e}")
                return {
                    "success": False,
                    "message": "Internal error while fetching YouTube information",
                    "error": str(e)
                }
    
    async def get_batch_youtube_info(
        self, 
        editing_codes: List[str]
    ) -> Dict[str, Any]:
        """
        Get YouTube info for multiple editing codes in batch
        
        Args:
            editing_codes: List of editing codes to get YouTube info for
            
        Returns:
            Dictionary mapping editing_code -> YouTubeVideoInfo
        """
        results = {}
        
        for editing_code in editing_codes:
            try:
                response = await self.get_youtube_info_by_editing_code(editing_code)
                if response.get("success") and response.get("data"):
                    results[editing_code] = response["data"]
            except Exception as e:
                logger.warning(f"Failed to get YouTube info for {editing_code}: {e}")
                continue
        
        logger.info(f"Batch YouTube fetch: {len(results)} successful out of {len(editing_codes)}")
        return results

# Global YouTube service instance
youtube_service = YouTubeService()