from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """Application settings and API configurations"""
    
    # Environment
    environment: str = "development"
    
    # HG Media API URLs
    auth_url: str = "https://accounts.hgmedia.app"
    stock_api_url: str = "https://stock-api.hgmedia.app"
    editing_api_url: str = "https://bientap.hg.media"
    
    # Authentication credentials
    client_id: str = "ai-client"
    client_secret: str = "3944a3bd-ce0e-5406-05af-300c0d8469fb"
    scope: str = "ai-integration-scope"
    
    # API Settings - ✅ Optimized timeouts
    timeout_seconds: int = 120  # Tăng từ 30s → 120s
    editing_timeout_seconds: int = 180  # Riêng cho editing API
    max_retries: int = 3
    page_size: int = 100
    
    # Large result handling - ✅ Thêm mới
    max_editing_codes_no_details: int = 100  # Không lấy details nếu > 100 codes
    max_editing_codes_per_request: int = 200  # Hard limit
    chunk_size_for_details: int = 20  # Lấy details theo chunk
    
    # Performance settings - ✅ Thêm mới
    enable_result_caching: bool = True
    cache_ttl_minutes: int = 30
    concurrent_detail_requests: int = 5  # Max concurrent requests cho details
    
    # Production settings (when environment="production")
    prod_auth_url: str = "https://accounts.hgmedia.app"
    prod_stock_api_url: str = "https://stock-api.hgmedia.app"
    prod_client_id: Optional[str] = None
    prod_client_secret: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def current_auth_url(self) -> str:
        """Get auth URL based on environment"""
        return self.prod_auth_url if self.environment == "production" else self.auth_url
    
    @property
    def current_stock_api_url(self) -> str:
        """Get stock API URL based on environment"""
        return self.prod_stock_api_url if self.environment == "production" else self.stock_api_url
    
    @property
    def current_client_id(self) -> str:
        """Get client ID based on environment"""
        if self.environment == "production":
            if not self.prod_client_id:
                raise ValueError("Production client_id not configured")
            return self.prod_client_id
        return self.client_id
    
    @property
    def current_client_secret(self) -> str:
        """Get client secret based on environment"""
        if self.environment == "production":
            if not self.prod_client_secret:
                raise ValueError("Production client_secret not configured")
            return self.prod_client_secret
        return self.client_secret
    
    # ✅ Thêm helper methods
    @property
    def should_limit_results(self) -> bool:
        """Should we limit results for performance"""
        return True  # Always limit in current version
    
    def get_timeout_for_editing_count(self, count: int) -> int:
        """Get dynamic timeout based on result count"""
        if count <= 50:
            return self.timeout_seconds
        elif count <= 100:
            return self.editing_timeout_seconds
        else:
            return self.editing_timeout_seconds * 2  # 6 minutes for very large

# Global settings instance
settings = Settings()