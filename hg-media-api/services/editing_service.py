import httpx
import logging
from typing import List, Optional, Dict, Any

from config.settings import settings
from models.schemas import EditingSearchRequest, EditingDetail

logger = logging.getLogger(__name__)

class EditingService:
    """Service for interacting with HG Media Editing System API"""
    
    def __init__(self):
        self.base_url = settings.editing_api_url
    
    async def search_by_resource_codes(
        self,
        resource_codes: List[str],
        union_search: bool = False
    ) -> List[str]:
        """
        Search for editing codes that use specific resource codes
        
        Args:
            resource_codes: List of resource file IDs to search for
            union_search: If True, find projects containing ALL resources.
                         If False, find projects containing ANY resource.
            
        Returns:
            List of editing codes (project IDs)
        """
        url = f"{self.base_url}/api/v1/editing/system/search"
        
        request_data = EditingSearchRequest(
            resourceFileIds=resource_codes,
            isUnionResourceFileIds=union_search,
            resourceTitleFiles=None,
            isUnionResourceTitleFile=None
        )
        
        headers = {"Content-Type": "application/json"}
        
        async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
            try:
                logger.info(f"Searching editing projects for {len(resource_codes)} resources")
                response = await client.post(
                    url,
                    headers=headers,
                    json=request_data.dict(exclude_none=True)
                )
                response.raise_for_status()
                
                editing_codes = response.json()
                logger.info(f"Found {len(editing_codes)} editing projects")
                return editing_codes
                
            except httpx.HTTPError as e:
                logger.error(f"Editing search API request failed: {e}")
                raise
    
    async def get_project_detail(self, editing_code: str, user_id: str = "") -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific editing project
        
        Args:
            editing_code: The editing project ID (HGED...)
            user_id: Optional user ID
            
        Returns:
            Dictionary with project details or None if not found
        """
        # FIXED: Use correct endpoint and request format
        url = f"{self.base_url}/api/v1/editing/system/detail"
        
        request_data = {
            "fileName": editing_code,  # Use editing_code as fileName
            "userId": user_id or ""    # Use empty string if user_id is None
        }
        
        headers = {"Content-Type": "application/json"}
        
        async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
            try:
                logger.info(f"Getting details for editing project: {editing_code}")
                logger.debug(f"Request URL: {url}")
                logger.debug(f"Request payload: {request_data}")
                
                response = await client.post(
                    url,
                    headers=headers,
                    json=request_data  # Use json parameter, not data
                )
                
                logger.debug(f"Response status: {response.status_code}")
                
                if response.status_code == 404:
                    logger.warning(f"Editing project {editing_code} not found")
                    return None
                
                response.raise_for_status()
                
                project_detail = response.json()
                logger.info(f"Successfully retrieved details for project: {editing_code}")
                logger.debug(f"Project metadata: {project_detail.get('metadata', {})}")
                logger.debug(f"Project statistics: {project_detail.get('statistics', {})}")
                
                return project_detail
                
            except httpx.HTTPError as e:
                logger.error(f"Editing detail API request failed: {e}")
                if hasattr(e, 'response') and e.response:
                    logger.error(f"Response status: {e.response.status_code}")
                    logger.error(f"Response text: {e.response.text}")
                
                # Return None instead of raising for 404
                if hasattr(e, 'response') and e.response.status_code == 404:
                    return None
                    
                raise
            except Exception as e:
                logger.error(f"Unexpected error getting project detail: {e}")
                raise
    
    async def get_multiple_project_details(
        self,
        editing_codes: List[str],
        user_id: str = ""
    ) -> List[Dict[str, Any]]:
        """
        Get details for multiple editing projects
        
        Args:
            editing_codes: List of editing project IDs
            user_id: Optional user ID
            
        Returns:
            List of project details (excludes projects that couldn't be found)
        """
        details = []
        
        for editing_code in editing_codes:
            try:
                detail = await self.get_project_detail(editing_code, user_id)
                if detail:
                    details.append(detail)
            except Exception as e:
                logger.warning(f"Failed to get details for {editing_code}: {e}")
                continue
        
        logger.info(f"Retrieved details for {len(details)} out of {len(editing_codes)} projects")
        return details
    
    async def find_projects_using_resource(
        self,
        resource_code: str,
        include_details: bool = False,
        user_id: str = ""
    ) -> Dict[str, Any]:
        """
        Find all projects that use a specific resource and optionally get their details
        
        Args:
            resource_code: Single resource code to search for
            include_details: Whether to include full project details
            user_id: Optional user ID for detail requests
            
        Returns:
            Dictionary with editing codes and optional details
        """
        # Search for projects using this resource
        editing_codes = await self.search_by_resource_codes([resource_code])
        
        result = {
            "resource_code": resource_code,
            "editing_codes": editing_codes,
            "total_projects": len(editing_codes)
        }
        
        if include_details and editing_codes:
            details = await self.get_multiple_project_details(editing_codes, user_id)
            result["project_details"] = details
        
        return result
    
    async def batch_find_projects(
        self,
        resource_codes: List[str],
        include_details: bool = False,
        user_id: str = ""
    ) -> List[Dict[str, Any]]:
        """
        Find projects for multiple resources in batch
        
        Args:
            resource_codes: List of resource codes to search for
            include_details: Whether to include full project details
            user_id: Optional user ID for detail requests
            
        Returns:
            List of results for each resource code
        """
        results = []
        
        for resource_code in resource_codes:
            try:
                result = await self.find_projects_using_resource(
                    resource_code, include_details, user_id
                )
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process resource {resource_code}: {e}")
                results.append({
                    "resource_code": resource_code,
                    "editing_codes": [],
                    "total_projects": 0,
                    "error": str(e)
                })
        
        return results

# Global editing service instance
editing_service = EditingService()