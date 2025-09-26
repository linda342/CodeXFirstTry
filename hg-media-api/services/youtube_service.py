import httpx
import logging
from typing import List, Optional, Dict, Any

from config.settings import settings

logger = logging.getLogger(__name__)

class YouTubeService:
    """Service for getting YouTube info from vanhanh-api"""
    
    def __init__(self):
        self.base_url = "https://vanhanh-api.hgmedia.dev"
    
    async def get_batch_youtube_info_by_editing_codes(
        self, 
        editing_codes: List[str]
    ) -> Dict[str, Any]:
        """
        Get YouTube video info for multiple editing codes (MBT) in batch
        
        Args:
            editing_codes: List of editing codes (MBT) to get YouTube info for
            
        Returns:
            Dictionary mapping editing_code -> list of YouTubeVideoInfo
        """
        if not editing_codes:
            return {}
            
        url = f"{self.base_url}/api/v1/videos/mbt"
        
        # Prepare request body with array of editing codes
        request_body = {
            "mbt": editing_codes
        }
        
        async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
            try:
                logger.info(f"Batch YouTube request for {len(editing_codes)} codes")
                logger.debug(f"Request URL: {url}")
                logger.debug(f"Request body: {request_body}")
                
                response = await client.post(
                    url,
                    json=request_body,
                    headers={'Content-Type': 'application/json'}
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Batch response: status={data.get('status')}, total_count={data.get('total_count', 0)}")
                logger.debug(f"Full response: {data}")
                
                # FIX: API returns 'results' not 'videos' at root level
                if data.get('status') == 'success' and data.get('results'):
                    results = {}
                    results_data = data['results']  # Changed from 'videos' to 'results'
                    logger.debug(f"Results data keys: {list(results_data.keys()) if isinstance(results_data, dict) else 'Not a dict'}")
                    
                    for editing_code in editing_codes:
                        if editing_code in results_data and results_data[editing_code]:
                            # FIX: API structure is results.{code}.videos[] not results.{code}[]
                            code_data = results_data[editing_code]
                            videos_list = code_data.get('videos', [])  # Get videos array from nested structure
                            
                            if isinstance(videos_list, list) and len(videos_list) > 0:
                                # Take first video if multiple videos exist for one editing code
                                video_data = videos_list[0]
                                logger.debug(f"Processing video data for {editing_code}: {video_data}")
                                
                                # Map API response to our expected format
                                youtube_info = {
                                    "editing_code": editing_code,
                                    "channel_name": video_data.get('channel_name', 'Unknown Channel'),
                                    "video_title": video_data.get('title', 'Untitled'),
                                    "youtube_id": video_data.get('video_id', ''),
                                    "youtube_url": video_data.get('video_url', ''),
                                    "view_count": video_data.get('view_count', 0),
                                    "like_count": video_data.get('like_count', 0),
                                    "dislike_count": video_data.get('dislike_count', 0),
                                    "comment_count": video_data.get('comment_count', 0),
                                    "created_at": video_data.get('created_at', ''),
                                    "thumbnail_url": f"https://img.youtube.com/vi/{video_data.get('video_id', '')}/maxresdefault.jpg"
                                }
                                
                                results[editing_code] = youtube_info
                                logger.info(f"Successfully mapped YouTube data for: {editing_code}")
                            else:
                                logger.warning(f"Empty or invalid videos list for {editing_code}: {videos_list}")
                        else:
                            logger.warning(f"No results found for editing code: {editing_code}")
                    
                    logger.info(f"Batch processing result: {len(results)} successful out of {len(editing_codes)}")
                    return results
                else:
                    logger.warning(f"Batch API returned unsuccessful status: {data.get('status')} or no results data")
                    return {}
                
            except httpx.HTTPError as e:
                logger.error(f"HTTP error in batch YouTube request: {e}")
                if hasattr(e, 'response') and e.response:
                    logger.error(f"Response status: {e.response.status_code}")
                    logger.error(f"Response text: {e.response.text}")
                return {}
            except Exception as e:
                logger.error(f"Unexpected error in batch YouTube request: {e}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
                return {}
    
    async def get_youtube_info_by_editing_code(self, editing_code: str) -> Dict[str, Any]:
        """
        Get YouTube video info for a single editing code (ALWAYS uses batch method)
        
        Args:
            editing_code: The editing code (MBT) to get YouTube info for
            
        Returns:
            Response dict with video info or empty if not found
        """
        try:
            logger.info(f"Getting YouTube info for single editing code via batch: {editing_code}")
            
            # ALWAYS use batch method with array of 1 element
            batch_results = await self.get_batch_youtube_info_by_editing_codes([editing_code])
            
            if editing_code in batch_results:
                logger.info(f"Found YouTube video for editing code: {editing_code}")
                return {
                    "success": True,
                    "message": "YouTube video information retrieved successfully",
                    "data": batch_results[editing_code]
                }
            else:
                logger.warning(f"No YouTube video found in batch response for: {editing_code}")
                return {
                    "success": False,
                    "message": f"No YouTube video found for editing code {editing_code}",
                    "data": None
                }
                
        except Exception as e:
            logger.error(f"Error in single YouTube request via batch for {editing_code}: {e}")
            return {
                "success": False,
                "message": "Internal error while fetching YouTube information",
                "error": str(e)
            }
    
    # Keep backward compatibility - alias for old method name
    async def get_batch_youtube_info(
        self, 
        editing_codes: List[str]
    ) -> Dict[str, Any]:
        """
        Backward compatibility method - alias for get_batch_youtube_info_by_editing_codes
        """
        return await self.get_batch_youtube_info_by_editing_codes(editing_codes)

# Global YouTube service instance
youtube_service = YouTubeService()