import httpx
import asyncio
from datetime import datetime, timedelta
from typing import Optional
import logging

from config.settings import settings

logger = logging.getLogger(__name__)

class HGMediaAuthService:
    """Service for handling HG Media authentication"""
    
    def __init__(self):
        self._token: Optional[str] = None
        self._token_expires_at: Optional[datetime] = None
        self._lock = asyncio.Lock()
    
    async def get_valid_token(self) -> str:
        """
        Get a valid access token, refreshing if necessary
        
        Returns:
            Valid access token
            
        Raises:
            httpx.HTTPError: If authentication fails
        """
        async with self._lock:
            if self._is_token_valid():
                return self._token
            
            logger.info("Token expired or missing, fetching new token...")
            await self._fetch_new_token()
            return self._token
    
    def _is_token_valid(self) -> bool:
        """Check if current token is valid and not expired"""
        if not self._token or not self._token_expires_at:
            return False
        
        # Add 60 second buffer before expiration
        buffer_time = datetime.now() + timedelta(seconds=60)
        return self._token_expires_at > buffer_time
    
    async def _fetch_new_token(self) -> None:
        """
        Fetch a new access token from HG Media Identity Server
        
        Raises:
            httpx.HTTPError: If authentication request fails
        """
        token_url = f"{settings.current_auth_url}/connect/token"
        
        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {
            "grant_type": "client_credentials",
            "client_id": settings.current_client_id,
            "client_secret": settings.current_client_secret,
            "scope": settings.scope
        }
        
        async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
            try:
                logger.info(f"Requesting token from {token_url}")
                response = await client.post(
                    token_url,
                    headers=headers,
                    data=data
                )
                response.raise_for_status()
                
                token_data = response.json()
                
                self._token = token_data["access_token"]
                expires_in = token_data.get("expires_in", 3600)  # Default 1 hour
                self._token_expires_at = datetime.now() + timedelta(seconds=expires_in)
                
                logger.info(f"Successfully obtained token, expires at {self._token_expires_at}")
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to fetch token: {e}")
                raise
            except KeyError as e:
                logger.error(f"Invalid token response format: {e}")
                raise httpx.HTTPError(f"Invalid token response: {e}")
    
    async def get_auth_headers(self) -> dict:
        """
        Get authorization headers for API requests
        
        Returns:
            Dict with Authorization header
        """
        token = await self.get_valid_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-Time-Zone": "Asia/Bangkok"
        }
    
    def invalidate_token(self) -> None:
        """Invalidate current token to force refresh on next request"""
        logger.info("Invalidating current token")
        self._token = None
        self._token_expires_at = None

# Global auth service instance
auth_service = HGMediaAuthService()