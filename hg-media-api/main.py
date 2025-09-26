from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import logging
import uvicorn

from config.settings import settings
from routers.api_router import router as api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting HG Media API Integration Service...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Auth URL: {settings.current_auth_url}")
    logger.info(f"Stock API URL: {settings.current_stock_api_url}")
    logger.info(f"Editing API URL: {settings.editing_api_url}")
    
    # Test authentication on startup
    try:
        from services.auth_service import auth_service
        token = await auth_service.get_valid_token()
        logger.info("✅ Authentication test successful")
    except Exception as e:
        logger.error(f"❌ Authentication test failed: {e}")
        logger.warning("API will start but authentication may fail")
    
    yield
    
    # Shutdown
    logger.info("Shutting down HG Media API Integration Service...")

# Create FastAPI application
app = FastAPI(
    title="HG Media API Integration",
    description="""
    API service to integrate HG Media Stock API and Editing System API.
    
    ## Features
    
    - **Find Editing Projects by Stock Link**: Input a HG Stock admin link to find all editing projects using that resource
    - **Resource Code Search**: Direct search by resource code (HGFI/HGFA/HGFV...)
    - **Stock Resources Listing**: Browse and filter stock resources with pagination
    - **Editing Project Details**: Get detailed information about editing projects
    - **Health Monitoring**: Check service status and authentication
    
    ## Authentication
    
    This service automatically handles authentication with HG Media Identity Server using Client Credentials flow.
    All API requests to HG Media services are automatically authenticated.
    
    ## Usage Examples
    
    1. **Find projects using a stock resource**:
       ```
       POST /api/v1/find-editing-by-stock-link
       {
         "stock_link": "https://stock-admin.hgmedia.dev/admin/resource/detail/..."
       }
       ```
    
    2. **Direct resource code search**:
       ```
       POST /api/v1/find-editing-by-resource-code?resource_code=HGFI123...
       ```
    
    3. **List stock resources**:
       ```
       GET /api/v1/stock-resources?page=1&size=10
       ```
    """,
    version="1.0.0",
    contact={
        "name": "HG Media Development Team",
        "email": "dev@hgmedia.vn"
    },
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware for production
if settings.environment == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"]  # Configure this for production
    )

# Include routers
app.include_router(api_router)

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with service information"""
    return {
        "service": "HG Media API Integration",
        "version": "1.0.0",
        "environment": settings.environment,
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/api/v1/health"
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return HTTPException(
        status_code=500,
        detail="Internal server error"
    )

if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.environment == "development" else False,
        log_level="info"
    )