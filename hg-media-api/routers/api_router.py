# File: routers/api_router.py

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
import logging
from datetime import date # <<< THÊM MỚI: Import 'date' để FastAPI có thể validate

from models.schemas import (
    FindEditingRequest, 
    FindEditingResponse, 
    EditingSearchResult,
    ApiError
)
from services.stock_service import stock_service
from services.editing_service import editing_service
from utils.link_parser import HGStockLinkParser
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from fastapi.responses import StreamingResponse
import asyncio
import json

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["HG Media Integration"])

@router.post(
    "/find-editing-by-stock-link",
    response_model=FindEditingResponse,
    summary="Find editing projects from HG Stock admin link",
    description="""
    Find all editing projects that use a resource from its HG Stock admin link.
    
    This API:
    1. Parses the HG Stock admin link to extract resource information
    2. Searches the Stock API to find the exact resource code
    3. Uses the Editing System API to find all projects using that resource
    4. Optionally returns detailed information about each project
    """
)
async def find_editing_by_stock_link(
    request: FindEditingRequest,
    include_details: bool = Query(False, description="Include detailed project information"),
    user_id: str = Query("", description="User ID for editing system requests")
):
    """Main endpoint to find editing projects from stock link"""
    try:
        # Step 1: Parse and validate the stock link
        logger.info(f"Processing stock link: {request.stock_link}")
        
        if not HGStockLinkParser.validate_stock_link(request.stock_link):
            raise HTTPException(
                status_code=400,
                detail="Invalid HG Stock admin link format"
            )
        
        # Step 2: Extract search criteria from the link
        search_criteria = HGStockLinkParser.extract_search_criteria(request.stock_link)
        if not search_criteria:
            raise HTTPException(
                status_code=400,
                detail="Could not extract search criteria from stock link"
            )
        
        # Step 3: Search Stock API to find the resource
        logger.info("Searching Stock API for matching resource...")
        resource = await stock_service.find_resource_by_admin_link(request.stock_link)
        
        if not resource:
            # If direct link match fails, try searching by media type and manual matching
            logger.info("Direct link match failed, trying broader search...")
            resources = await stock_service.search_resources(
                media_types=search_criteria['media_types'],
                page_size=100
            )
            
            # Try to find resource by matching parts of the admin link
            resource_id = search_criteria.get('resource_id', '')
            for r in resources:
                if resource_id in r.fileAdminLink:
                    resource = r
                    break
        
        if not resource:
            return FindEditingResponse(
                success=False,
                message="Resource not found in Stock API",
                data={
                    "stock_link": request.stock_link,
                    "search_criteria": search_criteria
                }
            )
        
        logger.info(f"Found resource: {resource.code}")
        
        # Step 4: Find editing projects using this resource
        logger.info("Searching for editing projects...")
        result = await editing_service.find_projects_using_resource(
            resource.code,
            include_details=include_details,
            user_id=user_id
        )
        
        # Step 5: Prepare response
        response_data = EditingSearchResult(
            resource_code=resource.code,
            stock_info=resource,
            editing_codes=result["editing_codes"],
            total_projects=result["total_projects"],
            details=result.get("project_details")
        )
        
        return FindEditingResponse(
            success=True,
            message=f"Found {result['total_projects']} projects using resource {resource.code}",
            data=response_data.dict()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing stock link: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.post(
    "/find-editing-by-resource-code",
    response_model=FindEditingResponse,
    summary="Find editing projects by resource code",
    description="Find all editing projects that use a specific resource code (HGFI/HGFA/HGFV...)"
)
async def find_editing_by_resource_code(
    resource_code: str,
    include_details: bool = Query(False, description="Include detailed project information"),
    user_id: str = Query("", description="User ID for editing system requests")
):
    """Find editing projects by resource code directly"""
    try:
        logger.info(f"Finding projects for resource code: {resource_code}")
        
        # Find editing projects
        result = await editing_service.find_projects_using_resource(
            resource_code,
            include_details=include_details,
            user_id=user_id
        )
        
        # Try to get stock information for this resource
        stock_info = await stock_service.find_resource_by_code(resource_code)
        
        response_data = EditingSearchResult(
            resource_code=resource_code,
            stock_info=stock_info,
            editing_codes=result["editing_codes"],
            total_projects=result["total_projects"],
            details=result.get("project_details")
        )
        
        return FindEditingResponse(
            success=True,
            message=f"Found {result['total_projects']} projects using resource {resource_code}",
            data=response_data.dict()
        )
        
    except Exception as e:
        logger.error(f"Error finding projects for resource {resource_code}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/stock-resources",
    summary="List stock resources with client-side date filtering",
    description="Get list of resources from Stock API with pagination and filtering (date filtering is client-side)"
)
async def list_stock_resources(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(100, ge=1, le=100, description="Page size"),
    media_types: Optional[List[int]] = Query(None, description="Media types to filter (0=image, 1=audio, 2=video)"),
    emails: Optional[List[str]] = Query(None, description="Email filters"),
    project_name: Optional[str] = Query(None, description="Filter by project name (case-insensitive, contains)"),
    start_date: Optional[date] = Query(None, description="Start date for filtering (YYYY-MM-DD) - CLIENT-SIDE FILTERING"),
    end_date: Optional[date] = Query(None, description="End date for filtering (YYYY-MM-DD) - CLIENT-SIDE FILTERING")
):
    """List stock resources with client-side date filtering"""
    try:
        # Check if date filtering is needed
        needs_date_filtering = start_date is not None or end_date is not None
        
        if needs_date_filtering:
            logger.info(f"🔄 Client-side date filtering requested: {start_date} to {end_date}")
        
        # Get resources with client-side filtering
        resources = await stock_service.search_resources(
            page_index=page,
            page_size=size,
            media_types=media_types,
            emails=emails,
            project_name=project_name,
            start_date=start_date,
            end_date=end_date
        )
        
        # Estimate total count for pagination
        if needs_date_filtering:
            # For date filtering, we need to estimate count differently
            # Since we can't get exact count without fetching all data
            if len(resources) == size:
                # Full page returned, likely more data available
                estimated_count = page * size + 50  # Estimate 50 more items
            else:
                # Partial page, this is likely the end
                estimated_count = (page - 1) * size + len(resources)
        else:
            # No date filtering, estimate based on page size
            if len(resources) == size:
                estimated_count = page * size + 100  # Conservative estimate
            else:
                estimated_count = (page - 1) * size + len(resources)
        
        logger.info(f"📊 Returning {len(resources)} resources (estimated total: {estimated_count})")
        
        return {
            "success": True,
            "page": page,
            "size": size,
            "count": estimated_count,  # Estimated count for pagination
            "resources": [r.dict() for r in resources],
            "client_side_filtering": needs_date_filtering,  # Flag to indicate client-side filtering
            "note": "Date filtering is performed client-side due to API limitations" if needs_date_filtering else None
        }
        
    except Exception as e:
        logger.error(f"Error listing stock resources: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

# Enhanced endpoint for accurate count (expensive operation)
@router.get(
    "/stock-resources-count",
    summary="Get accurate count of resources with filters",
    description="Get accurate count of resources matching filters (may be slow for date filtering)"
)
async def get_stock_resources_count(
    media_types: Optional[List[int]] = Query(None, description="Media types to filter"),
    emails: Optional[List[str]] = Query(None, description="Email filters"),
    project_name: Optional[str] = Query(None, description="Filter by project name"),
    start_date: Optional[date] = Query(None, description="Start date for filtering"),
    end_date: Optional[date] = Query(None, description="End date for filtering")
):
    """Get accurate count of resources matching filters (may be slow)"""
    try:
        logger.info("📊 Getting accurate count with filters (may take time for date filtering)")
        
        count = await stock_service.get_total_count_with_filters(
            media_types=media_types,
            emails=emails,
            project_name=project_name,
            start_date=start_date,
            end_date=end_date
        )
        
        return {
            "success": True,
            "total_count": count,
            "filters_applied": {
                "media_types": media_types,
                "emails": emails,
                "project_name": project_name,
                "start_date": start_date,
                "end_date": end_date
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting resources count: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "/stock-resources-date-range",
    summary="Get available date range for stock resources",
    description="Get min and max dates available in the system for smart date filtering"
)
async def get_stock_resources_date_range():
    """Get available date range for smart date picker suggestions"""
    try:
        logger.info("📅 Getting available date range for suggestions")
        
        # Fetch sample data to determine date range
        sample_resources = await stock_service.search_resources(
            page_index=1, 
            page_size=200  # Sample more data for better range detection
        )
        
        if not sample_resources:
            # Return today if no data
            today = date.today()
            return {
                "success": True,
                "min_date": today.isoformat(),
                "max_date": today.isoformat(),
                "total_sample": 0,
                "suggestion": "No data available"
            }
        
        # Extract dates
        dates = [r.createdDate.date() for r in sample_resources]
        min_date = min(dates)
        max_date = max(dates)
        
        # Calculate some useful suggestions
        from datetime import timedelta
        last_week = max_date - timedelta(days=7)
        last_month = max_date - timedelta(days=30)
        
        return {
            "success": True,
            "min_date": min_date.isoformat(),
            "max_date": max_date.isoformat(),
            "total_sample": len(sample_resources),
            "suggestions": {
                "all_time": {
                    "start": min_date.isoformat(),
                    "end": max_date.isoformat(),
                    "label": "All available data"
                },
                "last_week": {
                    "start": last_week.isoformat(),
                    "end": max_date.isoformat(),
                    "label": "Last 7 days"
                },
                "last_month": {
                    "start": last_month.isoformat(),
                    "end": max_date.isoformat(),
                    "label": "Last 30 days"
                },
                "today": {
                    "start": max_date.isoformat(),
                    "end": max_date.isoformat(), 
                    "label": "Today only"
                }
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting date range: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
        
        
@router.get(
    "/editing-project/{editing_code}",
    summary="Get editing project details",
    description="Get detailed information about a specific editing project"
)
async def get_editing_project_detail(
    editing_code: str,
    user_id: str = Query("", description="User ID for the request")
):
    """Get details for a specific editing project"""
    try:
        detail = await editing_service.get_project_detail(editing_code, user_id)
        
        if not detail:
            raise HTTPException(
                status_code=404,
                detail=f"Editing project {editing_code} not found"
            )
        
        return {
            "success": True,
            "editing_code": editing_code,
            "detail": detail
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting project details for {editing_code}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/health",
    summary="Health check",
    description="Check if the API is running and can authenticate with HG Media services"
)
async def health_check():
    """Health check endpoint"""
    try:
        # Test authentication
        from services.auth_service import auth_service
        token = await auth_service.get_valid_token()
        
        return {
            "status": "healthy",
            "message": "API is running and can authenticate with HG Media services",
            "has_token": bool(token)
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "message": f"Authentication failed: {str(e)}",
            "has_token": False
        }


# Thêm endpoint mới cho large results với pagination
@router.post(
    "/find-editing-by-resource-code-paginated",
    summary="Find editing projects by resource code with pagination",
    description="Handle large results with pagination to prevent timeouts"
)
async def find_editing_by_resource_code_paginated(
    resource_code: str,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Page size"),
    include_details: bool = Query(False, description="Include detailed project information"),
    user_id: str = Query("", description="User ID for editing system requests")
):
    """Find editing projects by resource code with pagination for large results"""
    try:
        logger.info(f"Paginated search for resource code: {resource_code}, page: {page}")
        
        # Get all editing codes first (this should be fast)
        result = await editing_service.find_projects_using_resource(
            resource_code,
            include_details=False,  # Never include details in first call
            user_id=user_id
        )
        
        total_projects = result["total_projects"]
        all_editing_codes = result["editing_codes"]
        
        # Calculate pagination
        start_idx = (page - 1) * page_size
        end_idx = min(start_idx + page_size, total_projects)
        paginated_codes = all_editing_codes[start_idx:end_idx]
        
        # Try to get stock information
        stock_info = await stock_service.find_resource_by_code(resource_code)
        
        # Conditionally get details if requested and page size is small
        details = None
        if include_details and page_size <= 20:  # Only for small pages
            try:
                details = await editing_service.get_multiple_project_details(
                    paginated_codes, user_id
                )
            except Exception as e:
                logger.warning(f"Failed to get details: {e}")
                details = None
        
        response_data = {
            "resource_code": resource_code,
            "stock_info": stock_info.dict() if stock_info else None,
            "editing_codes": paginated_codes,
            "total_projects": total_projects,
            "current_page": page,
            "page_size": page_size,
            "total_pages": (total_projects + page_size - 1) // page_size,
            "has_more": end_idx < total_projects,
            "details": details
        }
        
        return {
            "success": True,
            "message": f"Found {total_projects} projects (showing page {page})",
            "data": response_data
        }
        
    except Exception as e:
        logger.error(f"Error in paginated search for resource {resource_code}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

# Cập nhật endpoint cũ để detect large results và suggest pagination
@router.post(
    "/find-editing-by-resource-code",
    response_model=FindEditingResponse,
    summary="Find editing projects by resource code",
    description="Find all editing projects that use a specific resource code (HGFI/HGFA/HGFV...)"
)
async def find_editing_by_resource_code(
    resource_code: str,
    include_details: bool = Query(False, description="Include detailed project information"),
    user_id: str = Query("", description="User ID for editing system requests"),
    max_results: int = Query(100, ge=10, le=200, description="Maximum results to return")
):
    """Find editing projects by resource code directly with smart limiting"""
    try:
        logger.info(f"Finding projects for resource code: {resource_code}")
        
        # Quick check for total count first
        result = await editing_service.find_projects_using_resource(
            resource_code,
            include_details=False,
            user_id=user_id
        )
        
        total_projects = result["total_projects"]
        all_editing_codes = result["editing_codes"]
        
        # If too many results, limit and suggest pagination
        if total_projects > max_results:
            limited_codes = all_editing_codes[:max_results]
            warning_message = f"Found {total_projects} projects (showing first {max_results}). Use paginated endpoint for all results."
        else:
            limited_codes = all_editing_codes
            warning_message = f"Found {total_projects} projects using resource {resource_code}"
        
        # Try to get stock information
        stock_info = await stock_service.find_resource_by_code(resource_code)
        
        # Only get details for small result sets
        details = None
        if include_details and len(limited_codes) <= 20:
            try:
                details = await editing_service.get_multiple_project_details(
                    limited_codes, user_id
                )
            except Exception as e:
                logger.warning(f"Failed to get details for {len(limited_codes)} projects: {e}")
                details = None
        elif include_details:
            warning_message += " (Details skipped for large result set)"
        
        response_data = EditingSearchResult(
            resource_code=resource_code,
            stock_info=stock_info,
            editing_codes=limited_codes,
            total_projects=total_projects,
            details=details
        )
        
        return FindEditingResponse(
            success=True,
            message=warning_message,
            data=response_data.dict()
        )
        
    except Exception as e:
        logger.error(f"Error finding projects for resource {resource_code}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

# Thêm endpoint streaming cho very large results
@router.get(
    "/editing-codes-stream/{resource_code}",
    summary="Stream editing codes for very large results",
    description="Stream editing codes one by one to prevent memory issues"
)
async def stream_editing_codes(resource_code: str):
    """Stream editing codes for resources with huge numbers of projects"""
    
    async def generate_codes():
        try:
            # Get editing codes
            result = await editing_service.find_projects_using_resource(
                resource_code, include_details=False
            )
            
            # Stream header
            yield f"data: {json.dumps({'type': 'header', 'total': result['total_projects']})}\n\n"
            
            # Stream codes in chunks
            chunk_size = 10
            for i in range(0, len(result['editing_codes']), chunk_size):
                chunk = result['editing_codes'][i:i+chunk_size]
                yield f"data: {json.dumps({'type': 'codes', 'codes': chunk})}\n\n"
                await asyncio.sleep(0.1)  # Small delay to prevent overwhelming
            
            # Stream footer
            yield f"data: {json.dumps({'type': 'complete'})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(
        generate_codes(),
        media_type="text/plain",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )
    
    
# File: routers/api_router.py - Add new endpoints

@router.get(
    "/resources-by-editing-code/{editing_code}",
    summary="Get all resources used in an editing project",
    description="Reverse lookup: find all stock resources used in a specific editing project"
)
async def get_resources_by_editing_code(editing_code: str):
    """Get all stock resources used in a specific editing project"""
    try:
        logger.info(f"Finding resources used in editing code: {editing_code}")
        
        # Step 1: Get project details to find all resource codes used
        project_detail = await editing_service.get_project_detail(editing_code)
        
        if not project_detail:
            raise HTTPException(
                status_code=404,
                detail=f"Editing project {editing_code} not found"
            )
        
        # Step 2: Extract resource codes from project details
        # This assumes project_detail contains resource file IDs
        resource_codes = []
        if project_detail.get('resources'):
            # Extract resource codes from project resources
            # The exact structure depends on your editing system response
            for resource in project_detail.get('resources', {}).values():
                if isinstance(resource, list):
                    for item in resource:
                        if item.get('resourceFileId'):
                            resource_codes.append(item['resourceFileId'])
                elif resource.get('resourceFileId'):
                    resource_codes.append(resource['resourceFileId'])
        
        # Remove duplicates
        resource_codes = list(set(resource_codes))
        
        # Step 3: Get stock resource details for each code
        stock_resources = []
        for code in resource_codes:
            try:
                stock_resource = await stock_service.find_resource_by_code(code)
                if stock_resource:
                    stock_resources.append(stock_resource.dict())
            except Exception as e:
                logger.warning(f"Could not find stock resource for code {code}: {e}")
                continue
        
        return {
            "success": True,
            "editing_code": editing_code,
            "total_resources": len(stock_resources),
            "resource_codes": resource_codes,
            "resources": stock_resources,
            "project_metadata": {
                "title": project_detail.get('metadata', {}).get('title'),
                "duration": project_detail.get('metadata', {}).get('duration_formatted'),
                "statistics": project_detail.get('statistics', {})
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting resources for editing code {editing_code}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get(
    "/stock-resources-with-editing-filter",
    summary="List stock resources with editing code filter",
    description="Enhanced stock resources endpoint with editing code filtering"
)
async def list_stock_resources_with_editing_filter(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(100, ge=1, le=100, description="Page size"),
    media_types: Optional[List[int]] = Query(None, description="Media types to filter"),
    emails: Optional[List[str]] = Query(None, description="Email filters"),
    project_name: Optional[str] = Query(None, description="Filter by project name"),
    start_date: Optional[date] = Query(None, description="Start date for filtering"),
    end_date: Optional[date] = Query(None, description="End date for filtering"),
    # New parameter for editing codes
    editing_codes: Optional[List[str]] = Query(None, description="Filter by editing codes that use these resources"),
    used_in_projects: Optional[bool] = Query(None, description="Show only resources used in editing projects")
):
    """Enhanced stock resources listing with editing code filtering"""
    try:
        # Get base resources
        resources = await stock_service.search_resources(
            page_index=page,
            page_size=size,
            media_types=media_types,
            emails=emails,
            project_name=project_name,
            start_date=start_date,
            end_date=end_date
        )
        
        # If no editing filters requested, return normal response
        if not editing_codes and used_in_projects is None:
            return {
                "success": True,
                "page": page,
                "size": size,
                "count": len(resources),
                "resources": [r.dict() for r in resources],
                "filters_applied": {
                    "media_types": media_types,
                    "emails": emails,
                    "project_name": project_name,
                    "date_range": [start_date, end_date] if start_date and end_date else None
                }
            }
        
        # Enhanced filtering with editing codes
        enhanced_resources = []
        
        for resource in resources:
            resource_dict = resource.dict()
            
            # Check if this resource is used in editing projects
            editing_usage = await editing_service.find_projects_using_resource(
                resource.code, include_details=False
            )
            
            resource_dict['editing_usage'] = {
                'total_projects': editing_usage['total_projects'],
                'editing_codes': editing_usage['editing_codes'][:5],  # Show first 5
                'has_more': editing_usage['total_projects'] > 5
            }
            
            # Apply editing code filter if specified
            if editing_codes:
                # Check if any of the specified editing codes use this resource
                resource_editing_codes = set(editing_usage['editing_codes'])
                filter_editing_codes = set(editing_codes)
                if not resource_editing_codes.intersection(filter_editing_codes):
                    continue  # Skip this resource
            
            # Apply "used in projects" filter
            if used_in_projects is True and editing_usage['total_projects'] == 0:
                continue  # Skip unused resources
            elif used_in_projects is False and editing_usage['total_projects'] > 0:
                continue  # Skip used resources
            
            enhanced_resources.append(resource_dict)
        
        return {
            "success": True,
            "page": page,
            "size": size,
            "count": len(enhanced_resources),
            "resources": enhanced_resources,
            "filters_applied": {
                "media_types": media_types,
                "emails": emails,
                "project_name": project_name,
                "date_range": (
    [start_date.isoformat(), end_date.isoformat()]
    if start_date and end_date else None
),
                "editing_codes": editing_codes,
                "used_in_projects": used_in_projects
            },
            "enhancement": "editing_usage_included"
        }
        
    except Exception as e:
        logger.error(f"Error in enhanced stock resources listing: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.post(
    "/find-resources-by-editing-codes",
    summary="Batch find resources by multiple editing codes",
    description="Find all resources used across multiple editing projects"
)
async def find_resources_by_editing_codes(
    editing_codes: List[str],
    include_project_details: bool = Query(False, description="Include project metadata")
):
    """Find all resources used across multiple editing projects"""
    try:
        results = {}
        all_resource_codes = set()
        
        # Process each editing code
        for editing_code in editing_codes:
            try:
                # Get project details
                project_detail = await editing_service.get_project_detail(editing_code)
                if not project_detail:
                    results[editing_code] = {
                        "found": False,
                        "error": "Project not found"
                    }
                    continue
                
                # Extract resource codes (same logic as above)
                resource_codes = []
                if project_detail.get('resources'):
                    for resource in project_detail.get('resources', {}).values():
                        if isinstance(resource, list):
                            for item in resource:
                                if item.get('resourceFileId'):
                                    resource_codes.append(item['resourceFileId'])
                        elif resource.get('resourceFileId'):
                            resource_codes.append(resource['resourceFileId'])
                
                resource_codes = list(set(resource_codes))
                all_resource_codes.update(resource_codes)
                
                results[editing_code] = {
                    "found": True,
                    "resource_codes": resource_codes,
                    "total_resources": len(resource_codes)
                }
                
                if include_project_details:
                    results[editing_code]["project_metadata"] = {
                        "title": project_detail.get('metadata', {}).get('title'),
                        "duration": project_detail.get('metadata', {}).get('duration_formatted'),
                        "statistics": project_detail.get('statistics', {})
                    }
                
            except Exception as e:
                results[editing_code] = {
                    "found": False,
                    "error": str(e)
                }
        
        # Get stock details for all unique resource codes
        stock_resources_map = {}
        for code in all_resource_codes:
            try:
                stock_resource = await stock_service.find_resource_by_code(code)
                if stock_resource:
                    stock_resources_map[code] = stock_resource.dict()
            except Exception as e:
                logger.warning(f"Could not find stock resource for code {code}: {e}")
        
        return {
            "success": True,
            "editing_codes_processed": len(editing_codes),
            "total_unique_resources": len(all_resource_codes),
            "results_by_editing_code": results,
            "stock_resources": stock_resources_map,
            "summary": {
                "found_projects": sum(1 for r in results.values() if r.get('found')),
                "total_resource_references": sum(r.get('total_resources', 0) for r in results.values() if r.get('found')),
                "unique_resources": len(all_resource_codes)
            }
        }
        
    except Exception as e:
        logger.error(f"Error in batch editing codes processing: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
   
        
# File: routers/api_router.py - Add this new endpoint

from utils.creator_extractor import extract_creator_from_title, extract_date_from_title

@router.get(
    "/editing-project-resources/{editing_code}",
    summary="Get detailed resources used in editing project with creator info",
    description="Get comprehensive resource information for an editing project including extracted creator info"
)
async def get_editing_project_resources(editing_code: str):
    """FIXED: Table display and contributors validation"""
    try:
        logger.info(f"Getting detailed resources for editing code: {editing_code}")
        
        # Valid HG Media designers list
        VALID_DESIGNERS = {
            'thaonp@hgmedia.vn', 'tunglx@hgmedia.vn', 'thuynt1@hgmedia.vn', 
            'lytth@hgmedia.vn', 'daint@hgmedia.vn', 'kiennt1@hgmedia.vn',
            'khoanv@hgmedia.vn', 'anhpm@hgmedia.vn', 'nangdv@hgmedia.vn',
            'lynp@hgmedia.vn', 'datnt1@hgmedia.vn', 'thaipa@hgmedia.vn',
            'vandt@hgmedia.vn', 'khanhnq@hgmedia.vn', 'chinhltt@hgmedia.vn',
            'longvd@hgmedia.vn', 'namnt2@hgmedia.vn', 'thuongvnt@hgmedia.vn',
            'longnd2@hgmedia.vn', 'tungds@hgmedia.vn', 'duydh@hgmedia.vn',
            'thaipv@hgmedia.vn'
        }
        
        # Step 1: Get editing project details
        project_detail = await editing_service.get_project_detail(editing_code)
        
        if not project_detail:
            raise HTTPException(
                status_code=404,
                detail=f"Editing project {editing_code} not found"
            )
        
        # Step 2: Extract project info
        project_info = {
            "editing_code": editing_code,
            "title": project_detail.get('title', 'Untitled'),
            "duration_formatted": format_duration(project_detail.get('duration', 0)),
            "duration_seconds": project_detail.get('duration', 0) / 1000,
            "created_at": project_detail.get('createdDate', 'Unknown'),
            "editing_software": project_detail.get('editingSoftware', 0),
            "resource_type": project_detail.get('resourceType', 0)
        }
        
        # Step 3: Process resources with proper validation
        from utils.creator_extractor import extract_creator_from_title, extract_date_from_title
        
        resources_list = []  # For table display (unique resources only)
        unique_resources = set()
        all_usage_count = {"audio": 0, "video": 0, "image": 0, "generated": 0}
        
        resource_dtos = project_detail.get('resourceEditingDtos', [])
        
        for resource in resource_dtos:
            resource_id = resource.get('resourceFileId')
            resource_type_int = resource.get('resourceType', 0)
            
            # Map resource type
            type_mapping = {0: "audio", 1: "image", 2: "video"}
            resource_type_str = type_mapping.get(resource_type_int, "unknown")
            
            # Count all usage instances
            if resource_id:
                all_usage_count[resource_type_str] += 1
            else:
                all_usage_count["generated"] += 1
            
            # Skip generated content and duplicates for table display
            if not resource_id or resource_id in unique_resources:
                continue
                
            unique_resources.add(resource_id)
            
            title = resource.get('title', '')
            
            # Extract and validate creator
            extracted_creator = extract_creator_from_title(title)
            # Only use creator if in valid designers list
            creator_email = extracted_creator if extracted_creator in VALID_DESIGNERS else None
            created_date = extract_date_from_title(title)
            
            # Calculate usage duration
            start_time = resource.get('startTime', 0) / 1000
            end_time = resource.get('endTime', 0) / 1000
            usage_duration = max(0, end_time - start_time)
            
            resources_list.append({
                "resourceFileId": resource_id,
                "type": resource_type_str,
                "title": title,
                "creator_email": creator_email,  # Will be None if not valid designer
                "created_date": created_date,
                "usage_duration_seconds": usage_duration,
                "usage_duration_formatted": format_duration_seconds(usage_duration),
                "start_time": start_time,
                "end_time": end_time,
                "is_proven_origin": resource.get('isProvenOrigin', False),
                "origin_type": resource.get('originType', 0)
            })
        
        # Step 4: Statistics
        total_all_usage = sum(all_usage_count.values())
        
        resources_summary = {
            "total_resources": total_all_usage,  # All usage instances
            "total_unique_resources": len(unique_resources),  # Unique resources for table
            "audio_count": all_usage_count["audio"],
            "video_count": all_usage_count["video"],
            "image_count": all_usage_count["image"],
            "generated_count": all_usage_count["generated"],
            "creators_found": len([r for r in resources_list if r['creator_email']]),
            "with_dates": len([r for r in resources_list if r['created_date']])
        }
        
        # Step 5: Contributors breakdown (only valid designers)
        contributors_breakdown = {}
        for resource in resources_list:
            creator = resource['creator_email']
            if not creator:  # Skip if not valid designer
                continue
                
            if creator not in contributors_breakdown:
                contributors_breakdown[creator] = {
                    "creator": creator,
                    "resources_count": 0,
                    "resource_types": set(),
                    "resources": []
                }
            contributors_breakdown[creator]["resources_count"] += 1
            contributors_breakdown[creator]["resource_types"].add(resource['type'])
            contributors_breakdown[creator]["resources"].append(resource)
        
        # Convert sets to lists
        for contributor in contributors_breakdown.values():
            contributor["resource_types"] = list(contributor["resource_types"])
        
        return {
            "success": True,
            "message": f"Found {len(unique_resources)} unique resources ({total_all_usage} total usage instances)",
            "project_info": project_info,
            "resources_summary": resources_summary,
            "resources_list": sorted(resources_list, key=lambda x: x['type']),  # ✅ For table display
            "creators_breakdown": list(contributors_breakdown.values()),  # ✅ Only valid designers
            "debug_info": {
                "valid_designers_found": len(contributors_breakdown),
                "total_entries_processed": len(resource_dtos),
                "unique_resource_ids": len(unique_resources)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting editing project resources for {editing_code}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


def format_duration(milliseconds):
    """Convert milliseconds to MM:SS format"""
    if not milliseconds or milliseconds <= 0:
        return "Unknown"
    
    total_seconds = int(milliseconds / 1000)
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    return f"{minutes:02d}:{seconds:02d}"

def format_duration_seconds(seconds):
    """Convert seconds to MM:SS format"""
    if not seconds or seconds <= 0:
        return "Unknown"
    
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"

@router.get(
    "/youtube-advanced-metrics/{youtube_id}",
    summary="Get advanced YouTube metrics (MOCK DATA)",
    description="Get advanced YouTube analytics metrics - currently returns mock data"
)
async def get_youtube_advanced_metrics(youtube_id: str):
    """Get advanced YouTube metrics for detail view - MOCK DATA for now"""
    try:
        logger.info(f"Getting advanced YouTube metrics for: {youtube_id}")
        
        # MOCK DATA - Replace with real API call later
        import random
        from datetime import datetime, timedelta
        
        # Generate realistic mock data
        views = random.randint(50000, 5000000)
        likes = int(views * random.uniform(0.02, 0.08))  # 2-8% like rate
        
        mock_metrics = {
            "success": True,
            "youtube_id": youtube_id,
            "advanced_metrics": {
                # Performance Metrics
                "ctr_percentage": round(random.uniform(2.5, 15.0), 2),  # Click Through Rate
                "avg_view_duration_seconds": random.randint(30, 300),
                "avg_percentage_viewed": round(random.uniform(25.0, 85.0), 1),
                "retention_rate_30s": round(random.uniform(60.0, 95.0), 1),
                "bounce_rate": round(random.uniform(5.0, 25.0), 1),
                
                # Revenue Metrics (if monetized)
                "estimated_revenue_usd": round(random.uniform(10.0, 1000.0), 2),
                "rpm_usd": round(random.uniform(0.5, 5.0), 2),  # Revenue per mille
                "cpm_usd": round(random.uniform(1.0, 8.0), 2),  # Cost per mille
                
                # Audience Metrics  
                "unique_viewers": int(views * random.uniform(0.7, 0.9)),
                "returning_viewers_percentage": round(random.uniform(15.0, 45.0), 1),
                "new_viewers_percentage": round(random.uniform(55.0, 85.0), 1),
                
                # Traffic Sources
                "traffic_sources": {
                    "youtube_search": round(random.uniform(20.0, 50.0), 1),
                    "suggested_videos": round(random.uniform(25.0, 45.0), 1), 
                    "browse_features": round(random.uniform(5.0, 20.0), 1),
                    "external_sources": round(random.uniform(2.0, 15.0), 1),
                    "direct_or_unknown": round(random.uniform(5.0, 15.0), 1)
                },
                
                # Demographics (mock)
                "age_groups": {
                    "18-24": round(random.uniform(15.0, 35.0), 1),
                    "25-34": round(random.uniform(25.0, 40.0), 1),
                    "35-44": round(random.uniform(15.0, 25.0), 1),
                    "45-54": round(random.uniform(5.0, 15.0), 1),
                    "55+": round(random.uniform(5.0, 10.0), 1)
                },
                
                "gender_split": {
                    "male": round(random.uniform(40.0, 70.0), 1),
                    "female": round(random.uniform(30.0, 60.0), 1)
                },
                
                # Geographic data (top countries)
                "top_countries": [
                    {"country": "Vietnam", "percentage": round(random.uniform(40.0, 80.0), 1)},
                    {"country": "United States", "percentage": round(random.uniform(5.0, 20.0), 1)},
                    {"country": "Thailand", "percentage": round(random.uniform(3.0, 15.0), 1)},
                    {"country": "Singapore", "percentage": round(random.uniform(2.0, 10.0), 1)},
                ]
            },
            "generated_at": datetime.now().isoformat(),
            "data_period": "last_30_days",
            "note": "This is mock data. Real implementation will use YouTube Analytics API."
        }
        
        return mock_metrics
        
    except Exception as e:
        logger.error(f"Error generating YouTube metrics for {youtube_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
        
        
@router.post(
    "/batch-youtube-info",
    summary="Get YouTube info for multiple editing codes",
    description="Get YouTube information for multiple editing codes in batch using optimized API"
)
async def get_batch_youtube_info(editing_codes: List[str]):
    """Get YouTube info for multiple editing codes using batch API"""
    try:
        from services.youtube_service import youtube_service
        logger.info(f"Batch YouTube info request for {len(editing_codes)} codes")
        
        if len(editing_codes) > 100:  # Increase limit since we're using batch API
            raise HTTPException(
                status_code=400,
                detail="Too many editing codes. Maximum 100 codes per batch."
            )
        
        # Use the new batch API method
        results = await youtube_service.get_batch_youtube_info_by_editing_codes(editing_codes)
        
        return {
            "success": True,
            "message": f"Retrieved YouTube info for {len(results)} out of {len(editing_codes)} codes",
            "data": results,
            "total_requested": len(editing_codes),
            "total_found": len(results),
            "batch_processed": True  # Flag to indicate this used batch API
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch YouTube info: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.post(
    "/batch-youtube-status",
    summary="Get YouTube status for multiple editing codes with sorting",
    description="Get YouTube status (has/not has video) for multiple editing codes and sort them with YouTube videos first"
)
async def get_batch_youtube_status(editing_codes: List[str]):
    """Get YouTube status for multiple editing codes with smart sorting"""
    try:
        from services.youtube_service import youtube_service
        logger.info(f"Batch YouTube status request for {len(editing_codes)} codes")
        
        if len(editing_codes) > 200:  # Higher limit for status check
            raise HTTPException(
                status_code=400,
                detail="Too many editing codes. Maximum 200 codes per batch for status check."
            )
        
        # Get YouTube info for all codes
        youtube_results = await youtube_service.get_batch_youtube_info_by_editing_codes(editing_codes)
        
        # Create status data for each editing code
        status_data = []
        with_youtube = 0
        without_youtube = 0
        
        for code in editing_codes:
            if code in youtube_results:
                # Has YouTube video
                youtube_info = youtube_results[code]
                status_data.append({
                    "editing_code": code,
                    "status": "has_youtube",
                    "youtube_id": youtube_info.get("youtube_id", ""),
                    "video_title": youtube_info.get("video_title", ""),
                    "channel_name": youtube_info.get("channel_name", ""),
                    "view_count": youtube_info.get("view_count", 0),
                    "like_count": youtube_info.get("like_count", 0),
                    "dislike_count": youtube_info.get("dislike_count", 0),
                    "comment_count": youtube_info.get("comment_count", 0),
                    "created_at": youtube_info.get("created_at", ""),
                    "thumbnail_url": youtube_info.get("thumbnail_url", "")
                })
                with_youtube += 1
            else:
                # No YouTube video
                status_data.append({
                    "editing_code": code,
                    "status": "no_youtube",
                    "youtube_id": None,
                    "video_title": None,
                    "channel_name": None,
                    "view_count": 0,
                    "like_count": 0,
                    "dislike_count": 0,
                    "comment_count": 0,
                    "created_at": None,
                    "thumbnail_url": None
                })
                without_youtube += 1
        
        # Sort: YouTube videos first, then by view count (descending), then by editing code
        sorted_data = sorted(status_data, key=lambda x: (
            0 if x["status"] == "has_youtube" else 1,  # YouTube first
            -x["view_count"] if x["view_count"] else 0,  # Higher views first
            x["editing_code"]  # Alphabetical by code
        ))
        
        # Extract sorted editing codes for frontend
        sorted_codes = [item["editing_code"] for item in sorted_data]
        
        return {
            "success": True,
            "message": f"Status checked: {with_youtube} with YouTube, {without_youtube} without",
            "data": {
                "total_checked": len(editing_codes),
                "with_youtube": with_youtube,
                "without_youtube": without_youtube,
                "sorted_codes": sorted_codes,  # For frontend to reorder
                "status_details": sorted_data  # Full details for each code
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch YouTube status: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )