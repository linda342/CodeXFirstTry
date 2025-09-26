# File: services/stock_service.py

import httpx
import logging
from typing import List, Optional, Dict, Any
from datetime import date # <<< THÊM MỚI: Import 'date' để sử dụng type hint

from config.settings import settings
from services.auth_service import auth_service
from models.schemas import StockResource, StockApiRequest

logger = logging.getLogger(__name__)

class StockService:
    """Service for interacting with HG Media Stock API"""
    
    def __init__(self):
        self.base_url = settings.current_stock_api_url
    
    # <<< CẬP NHẬT: Thêm các tham số filter mới vào chữ ký của hàm
    async def search_resources(
        self,
        page_index: int = 1,
        page_size: int = 100,
        media_types: Optional[List[int]] = None,
        emails: Optional[List[str]] = None,
        project_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[StockResource]:
    # >>> KẾT THÚC PHẦN CẬP NHẬT
        """
        Search for resources using Stock API
        
        Args:
            page_index: Page number (starts from 1)
            page_size: Number of items per page
            media_types: List of media types to filter (0=image, 1=audio, 2=video)
            emails: List of emails to filter by
            project_name: Filter by project name (contains)
            start_date: Start date for filtering
            end_date: End date for filtering
            
        Returns:
            List of StockResource objects
        """
        url = f"{self.base_url}/api/v1/mkt1/upload-report"
        
        # <<< CẬP NHẬT: Truyền các tham số filter mới vào StockApiRequest
        request_data = StockApiRequest(
            pageIndex=page_index,
            pageSize=page_size,
            mediaTypes=media_types or [0, 1, 2],
            emails=emails,
            projectName=project_name,
            startDate=start_date,
            endDate=end_date
        )
        # >>> KẾT THÚC PHẦN CẬP NHẬT
        
        headers = await auth_service.get_auth_headers()
        
        async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
            try:
                logger.info(f"Searching resources: page={page_index}, size={page_size}")
                # <<< CẬP NHẬT: Sử dụng exclude_none=True để không gửi các trường có giá trị None
                response = await client.post(
                    url,
                    headers=headers,
                    json=request_data.dict(exclude_none=True)
                )
                # >>> KẾT THÚC PHẦN CẬP NHẬT
                response.raise_for_status()
                
                data = response.json()
                resources = [StockResource(**item) for item in data]
                
                logger.info(f"Found {len(resources)} resources")
                return resources
                
            except httpx.HTTPError as e:
                logger.error(f"Stock API request failed: {e}")
                # Try to invalidate token if unauthorized
                if response.status_code == 401:
                    auth_service.invalidate_token()
                raise
    
    async def find_resource_by_code(self, resource_code: str) -> Optional[StockResource]:
        """
        Find a specific resource by its code
        
        Args:
            resource_code: Resource code (e.g., HGFI1234...)
            
        Returns:
            StockResource if found, None otherwise
        """
        # Search through pages to find the resource
        page = 1
        max_pages = 10  # Limit search to prevent infinite loop
        
        while page <= max_pages:
            resources = await self.search_resources(
                page_index=page,
                page_size=100
            )
            
            # Look for matching code
            for resource in resources:
                if resource.code == resource_code:
                    logger.info(f"Found resource {resource_code} on page {page}")
                    return resource
            
            # If we got less than page_size results, we've reached the end
            if len(resources) < 100:
                break
            
            page += 1
        
        logger.warning(f"Resource {resource_code} not found in {max_pages} pages")
        return None
    
    async def find_resource_by_admin_link(self, admin_link: str) -> Optional[StockResource]:
        """
        Find resource by matching admin link
        
        Args:
            admin_link: HG Stock admin link
            
        Returns:
            StockResource if found, None otherwise
        """
        # Search through pages to find matching admin link
        page = 1
        max_pages = 10
        
        while page <= max_pages:
            resources = await self.search_resources(
                page_index=page,
                page_size=100
            )
            
            for resource in resources:
                if resource.fileAdminLink == admin_link:
                    logger.info(f"Found resource by admin link on page {page}")
                    return resource
            
            if len(resources) < 100:
                break
            
            page += 1
        
        logger.warning(f"Resource with admin link not found")
        return None
    
    async def get_all_resource_codes(
        self,
        media_types: Optional[List[int]] = None,
        emails: Optional[List[str]] = None
    ) -> List[str]:
        """
        Get all resource codes (useful for batch operations)
        
        Args:
            media_types: Filter by media types
            emails: Filter by emails
            
        Returns:
            List of all resource codes
        """
        all_codes = []
        page = 1
        
        while True:
            resources = await self.search_resources(
                page_index=page,
                page_size=100,
                media_types=media_types,
                emails=emails
            )
            
            codes = [resource.code for resource in resources]
            all_codes.extend(codes)
            
            # If we got less than 100 results, we've reached the end
            if len(resources) < 100:
                break
            
            page += 1
        
        logger.info(f"Retrieved {len(all_codes)} total resource codes")
        return all_codes

# Global stock service instance
stock_service = StockService()