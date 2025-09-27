# services/stock_service.py - FINAL VERSION WITH CLIENT-SIDE DATE FILTERING

import httpx
import logging
from typing import List, Optional, Dict, Any
from datetime import date, timedelta

from config.settings import settings
from services.auth_service import auth_service
from models.schemas import StockResource

logger = logging.getLogger(__name__)


class StockService:
    """Service for interacting with HG Media Stock API with client-side date filtering"""

    def __init__(self):
        self.base_url = settings.current_stock_api_url

# services/stock_service.py - Enhanced with smart date suggestions

    async def search_resources(
        self,
        page_index: int = 1,
        page_size: int = 100,
        media_types: Optional[List[int]] = None,
        emails: Optional[List[str]] = None,
        project_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[StockResource]:
        """Search for resources with CLIENT-SIDE date filtering and smart suggestions"""
        
        url = f"{self.base_url}/api/v1/mkt1/upload-report"
        needs_date_filtering = start_date is not None or end_date is not None
        
        if needs_date_filtering:
            logger.info(f"📅 Client-side date filtering: {start_date} to {end_date}")
            fetch_page_size = min(1000, page_size * 10)
            fetch_pages = 3
        else:
            fetch_page_size = page_size
            fetch_pages = 1

        # Build payload
        payload = {
            "pageIndex": 1,
            "pageSize": fetch_page_size,
            "mediaTypes": media_types or [0, 1, 2],
        }

        if emails:
            payload["emails"] = emails
        if project_name:
            payload["projectName"] = project_name

        headers = await auth_service.get_auth_headers()
        all_resources = []

        async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
            try:
                # Fetch data
                for fetch_page in range(1, fetch_pages + 1):
                    payload["pageIndex"] = fetch_page
                    
                    logger.info(f"Fetching page {fetch_page} for filtering (pageSize: {fetch_page_size})")
                    
                    response = await client.post(url, headers=headers, json=payload)
                    response.raise_for_status()
                    
                    data = response.json()
                    page_resources = [StockResource(**item) for item in data]
                    all_resources.extend(page_resources)
                    
                    if len(page_resources) < fetch_page_size:
                        break
                
                logger.info(f"Total fetched: {len(all_resources)} resources")

                # 🆕 ENHANCED: Smart date analysis
                if needs_date_filtering and all_resources:
                    # Analyze available date range
                    dates = [r.createdDate.date() for r in all_resources]
                    available_min = min(dates)
                    available_max = max(dates)
                    
                    logger.info(f"📊 DATE RANGE ANALYSIS:")
                    logger.info(f"   Requested: {start_date} to {end_date}")
                    logger.info(f"   Available: {available_min} to {available_max}")
                    
                    # Check if requested range has any overlap with available data
                    requested_start = start_date or available_min
                    requested_end = end_date or available_max
                    
                    has_overlap = (requested_start <= available_max and 
                                requested_end >= available_min)
                    
                    if not has_overlap:
                        logger.warning(f"⚠️ NO OVERLAP: Requested range {requested_start} to {requested_end} has no data")
                        logger.warning(f"💡 SUGGESTION: Try range {available_min} to {available_max}")
                    else:
                        logger.info(f"✅ OVERLAP EXISTS: Filtering will find data")

                # CLIENT-SIDE DATE FILTERING
                if needs_date_filtering:
                    filtered_resources = []
                    
                    for resource in all_resources:
                        resource_date = resource.createdDate.date()
                        
                        # Check date range
                        if start_date and resource_date < start_date:
                            continue
                        if end_date and resource_date > end_date:
                            continue
                            
                        filtered_resources.append(resource)
                    
                    logger.info(f"After date filtering: {len(filtered_resources)} resources (was {len(all_resources)})")
                    
                    # 🆕 SMART SUGGESTIONS when no results
                    if len(filtered_resources) == 0 and len(all_resources) > 0:
                        dates = [r.createdDate.date() for r in all_resources[:50]]  # Sample first 50
                        suggested_start = min(dates) 
                        suggested_end = max(dates)
                        
                        logger.info(f"💡 SMART SUGGESTION:")
                        logger.info(f"   No data in requested range {start_date} to {end_date}")
                        logger.info(f"   Suggested range: {suggested_start} to {suggested_end}")
                        logger.info(f"   Total available data: {len(all_resources)} resources")
                    
                    all_resources = filtered_resources
                
                # CLIENT-SIDE PAGINATION
                start_idx = (page_index - 1) * page_size
                end_idx = start_idx + page_size
                paginated_resources = all_resources[start_idx:end_idx]
                
                logger.info(f"After pagination: {len(paginated_resources)} resources (page {page_index}, size {page_size})")
                
                return paginated_resources

            except httpx.HTTPError as e:
                logger.error(f"Stock API request failed: {e}")
                if hasattr(e, 'response') and e.response and e.response.status_code == 401:
                    auth_service.invalidate_token()
                raise

    async def get_available_date_range(self) -> Dict[str, date]:
        """Get the available date range in the system for smart suggestions"""
        try:
            # Fetch a sample of recent data to determine available range
            resources = await self.search_resources(page_index=1, page_size=100)
            
            if not resources:
                return {"min_date": date.today(), "max_date": date.today()}
            
            dates = [r.createdDate.date() for r in resources]
            return {
                "min_date": min(dates),
                "max_date": max(dates)
            }
        except Exception as e:
            logger.error(f"Error getting date range: {e}")
            return {"min_date": date.today(), "max_date": date.today()}
    
    async def get_total_count_with_filters(
        self,
        media_types: Optional[List[int]] = None,
        emails: Optional[List[str]] = None,
        project_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> int:
        """
        Get total count of resources matching filters (for pagination)
        This is needed for client-side filtering to work with pagination
        """
        needs_date_filtering = start_date is not None or end_date is not None
        
        if not needs_date_filtering:
            # If no date filtering, we can estimate count from a single API call
            resources = await self.search_resources(
                page_index=1,
                page_size=100,
                media_types=media_types,
                emails=emails,
                project_name=project_name
            )
            # This is an estimate - API doesn't provide total count
            return len(resources) * 10  # Rough estimation
        
        # For date filtering, we need to fetch all data to count
        # This is expensive but necessary for accurate pagination
        all_resources = []
        page = 1
        
        while page <= 10:  # Limit to prevent infinite loop
            resources = await self.search_resources(
                page_index=page,
                page_size=1000,
                media_types=media_types,
                emails=emails,
                project_name=project_name,
                start_date=start_date,
                end_date=end_date,
            )
            
            if not resources:
                break
                
            all_resources.extend(resources)
            
            if len(resources) < 1000:
                break
                
            page += 1
        
        return len(all_resources)
    
    async def find_resource_by_code(self, resource_code: str) -> Optional[StockResource]:
        """Find a specific resource by its code"""
        page = 1
        max_pages = 10
        
        while page <= max_pages:
            resources = await self.search_resources(page_index=page, page_size=100)
            
            for resource in resources:
                if resource.code == resource_code:
                    logger.info(f"Found resource {resource_code} on page {page}")
                    return resource
            
            if len(resources) < 100:
                break
            page += 1
        
        logger.warning(f"Resource {resource_code} not found in {max_pages} pages")
        return None
    
    async def find_resource_by_admin_link(self, admin_link: str) -> Optional[StockResource]:
        """Find resource by matching admin link"""
        page = 1
        max_pages = 10
        
        while page <= max_pages:
            resources = await self.search_resources(page_index=page, page_size=100)
            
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
        """Get all resource codes (useful for batch operations)"""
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
            
            if len(resources) < 100:
                break
            
            page += 1
        
        logger.info(f"Retrieved {len(all_codes)} total resource codes")
        return all_codes

# Global stock service instance
stock_service = StockService()