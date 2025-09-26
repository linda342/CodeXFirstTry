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
    summary="List stock resources",
    description="Get list of resources from Stock API with pagination and filtering"
)
# <<< CẬP NHẬT: Thêm các Query parameter mới cho endpoint
async def list_stock_resources(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(100, ge=1, le=100, description="Page size"),
    media_types: Optional[List[int]] = Query(None, description="Media types to filter (0=image, 1=audio, 2=video)"),
    emails: Optional[List[str]] = Query(None, description="Email filters"),
    project_name: Optional[str] = Query(None, description="Filter by project name (case-insensitive, contains)"),
    start_date: Optional[date] = Query(None, description="Start date for filtering (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date for filtering (YYYY-MM-DD)")
):
# >>> KẾT THÚC PHẦN CẬP NHẬT
    """List stock resources with filtering"""
    try:
        # <<< CẬP NHẬT: Truyền các tham số filter mới vào service
        resources = await stock_service.search_resources(
            page_index=page,
            page_size=size,
            media_types=media_types,
            emails=emails,
            project_name=project_name,
            start_date=start_date,
            end_date=end_date
        )
        # >>> KẾT THÚC PHẦN CẬP NHẬT
        
        return {
            "success": True,
            "page": page,
            "size": size,
            "count": len(resources),
            "resources": [r.dict() for r in resources]
        }
        
    except Exception as e:
        logger.error(f"Error listing stock resources: {e}")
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
                "date_range": [start_date, end_date] if start_date and end_date else None,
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
# Add these endpoints to the END of routers/api_router.py file

# NEW: YouTube Information Endpoints
@router.get(
    "/youtube-info/{editing_code}",
    summary="Get YouTube video information by editing code",
    description="Get YouTube video information for a specific editing code (MBT) from vanhanh-api"
)
async def get_youtube_info(editing_code: str):
    """Get YouTube video information for an editing code"""
    try:
        from services.youtube_service import youtube_service
        logger.info(f"Getting YouTube info for editing code: {editing_code}")
        
        result = await youtube_service.get_youtube_info_by_editing_code(editing_code)
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting YouTube info for {editing_code}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.post(
    "/batch-youtube-info",
    summary="Get YouTube info for multiple editing codes",
    description="Get YouTube information for multiple editing codes in batch"
)
async def get_batch_youtube_info(editing_codes: List[str]):
    """Get YouTube info for multiple editing codes"""
    try:
        from services.youtube_service import youtube_service
        logger.info(f"Batch YouTube info request for {len(editing_codes)} codes")
        
        if len(editing_codes) > 50:  # Limit batch size
            raise HTTPException(
                status_code=400,
                detail="Too many editing codes. Maximum 50 codes per batch."
            )
        
        results = await youtube_service.get_batch_youtube_info(editing_codes)
        
        return {
            "success": True,
            "message": f"Retrieved YouTube info for {len(results)} out of {len(editing_codes)} codes",
            "data": results,
            "total_requested": len(editing_codes),
            "total_found": len(results)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch YouTube info: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )