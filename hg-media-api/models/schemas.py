# File: models/schemas.py

from pydantic import BaseModel, HttpUrl, validator
from typing import List, Optional, Union
from datetime import datetime, date  # <<< CẬP NHẬT: Thêm 'date' để xử lý kiểu ngày tháng


# Request Models
class FindEditingRequest(BaseModel):
    """Request model for finding editing codes from stock link"""
    stock_link: str
    
    @validator('stock_link')
    def validate_stock_link(cls, v):
        """Validate that the link is from HG Stock admin"""
        if not v.startswith(('https://stock-admin.hgmedia.dev', 'https://stock-admin.hgmedia.app')):
            raise ValueError('Invalid HG Stock admin link')
        return v

class StockApiRequest(BaseModel):
    """Request model for Stock API"""
    pageIndex: int = 1
    pageSize: int = 100
    mediaTypes: Optional[List[int]] = [0, 1, 2]  # 0=image, 1=audio, 2=video
    emails: Optional[List[str]] = None
    
    # <<< THÊM MỚI: Các trường filter mới sẽ được thêm vào đây
    projectName: Optional[str] = None
    startDate: Optional[date] = None
    endDate: Optional[date] = None
    # >>> KẾT THÚC PHẦN THÊM MỚI

class EditingSearchRequest(BaseModel):
    """Request model for Editing System search"""
    resourceFileIds: List[str]
    isUnionResourceFileIds: bool = False
    resourceTitleFiles: Optional[List[str]] = None
    isUnionResourceTitleFile: Optional[bool] = None

# Response Models
class StockResource(BaseModel):
    """Stock API resource response model"""
    mediaType: int
    code: str
    projectName: Optional[str]
    fileAdminLink: str
    createdDate: datetime
    email: str

class EditingResource(BaseModel):
    """Editing system resource model"""
    title: str
    startTime: float
    endTime: float
    inPointTime: float
    outPointTime: float
    resourceFileId: Optional[str]
    isProvenOrigin: bool
    originType: int

class EditingDetail(BaseModel):
    """Editing system detail response model"""
    metadata: Optional[dict] = None  # Was required
    statistics: Optional[dict] = None  # Was required  
    resources: Optional[dict] = None  # Was required
    raw_data: Optional[dict] = None

class FindEditingResponse(BaseModel):
    """Main API response model"""
    success: bool
    message: str
    data: Optional[dict] = None
    
class EditingSearchResult(BaseModel):
    """Response for finding editing codes"""
    resource_code: str
    stock_info: Optional[StockResource] = None
    editing_codes: List[str]
    total_projects: int
    details: Optional[List[EditingDetail]] = None

class ApiError(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    details: Optional[str] = None
    
    
# File: models/schemas.py - Add these models at the end

# YouTube Integration Models (Real API Response)
class YouTubeVideoInfo(BaseModel):
    """YouTube video information from vanhanh-api"""
    editing_code: str
    channel_name: str
    video_title: str
    youtube_id: str
    youtube_url: str
    view_count: int
    like_count: int
    dislike_count: int
    comment_count: int
    created_at: str  # ISO datetime string
    thumbnail_url: Optional[str] = None
    duration: Optional[str] = None
    description: Optional[str] = None

class YouTubeApiResponse(BaseModel):
    """Response from YouTube service"""
    success: bool
    message: str
    data: Optional[YouTubeVideoInfo] = None
    error: Optional[str] = None