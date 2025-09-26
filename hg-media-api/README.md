# HG Media API Integration Service

<div align="center">

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Swagger](https://img.shields.io/badge/-Swagger-%23Clojure?style=for-the-badge&logo=swagger&logoColor=white)

**API tích hợp hệ sinh thái HG Media để tra cứu mối liên kết giữa tài nguyên Stock và các dự án Editing**

[📖 Documentation](#-documentation) •
[🚀 Quick Start](#-quick-start) •
[🔧 API Reference](#-api-reference) •
[💡 Examples](#-examples) •
[🛠️ Development](#️-development)

</div>

---

## 📝 Tổng quan

**HG Media API Integration Service** là một RESTful API service được xây dựng để giải quyết bài toán tra cứu ngược từ **HG Stock admin links** đến **các dự án Editing** sử dụng tài nguyên đó.

### 🎯 Vấn đề giải quyết

Khi Designer có một link HG Stock admin (ví dụ: `https://stock-admin.hgmedia.dev/admin/resource/detail/...`), họ muốn biết:
- **Tài nguyên này có mã code gì?**
- **Đã được sử dụng trong dự án Editing nào?**  
- **Bao nhiêu dự án đang sử dụng tài nguyên này?**
- **Chi tiết các dự án sử dụng?**

### 🏗️ Kiến trúc hệ thống

hg-media-api/
├── main.py                 # FastAPI entry point  
├── requirements.txt        # Dependencies
├── config/settings.py      # Configuration management
├── services/               # API integration services
│   ├── auth_service.py    # HG Media authentication
│   ├── stock_service.py   # Stock API integration  
│   └── editing_service.py # Editing System API
├── models/schemas.py       # Pydantic models
├── utils/link_parser.py    # Stock link parsing
├── routers/api_router.py   # API endpoints
├── test_api.py            # Testing script
├── .env.example           # Environment template
└── README.md              # Complete documentation

```mermaid
graph LR
    A[Stock Admin Link] --> B[API Service]
    B --> C[Stock API]
    B --> D[Editing System API]
    B --> E[Identity Server]
    
    C --> F[Resource Code]
    F --> D
    D --> G[Editing Projects List]
    
    E --> B
    
    style A fill:#e1f5fe
    style G fill:#e8f5e8
    style B fill:#fff3e0
```

### 🔄 Flow hoạt động

1. **Input**: Designer cung cấp HG Stock admin link
2. **Parse**: Trích xuất thông tin từ link (media type, resource ID)
3. **Search Stock API**: Tìm resource code tương ứng (HGFI/HGFA/HGFV...)
4. **Query Editing System**: Tìm tất cả editing projects sử dụng resource đó
5. **Response**: Trả về danh sách editing codes + metadata

---

## 🌟 Features

### ✨ Core Features

- **🔗 Stock Link to Editing Projects**: Tra cứu ngược từ stock link đến editing projects
- **🔍 Resource Code Search**: Tìm kiếm trực tiếp bằng resource code
- **📊 Comprehensive Data**: Thông tin đầy đủ về tài nguyên và projects
- **🔐 Auto Authentication**: Tự động xử lý OAuth2 với HG Media Identity Server
- **📖 Interactive Docs**: Swagger UI tích hợp sẵn

### 🛡️ Production Ready

- **⚡ High Performance**: Async/await với httpx client
- **🔄 Token Management**: Tự động refresh access tokens
- **📝 Comprehensive Logging**: Chi tiết mọi hoạt động
- **🚨 Error Handling**: Xử lý lỗi toàn diện với retry logic
- **🔧 Health Monitoring**: Endpoint kiểm tra trạng thái service

### 🎛️ Advanced Features

- **📄 Pagination Support**: Hỗ trợ phân trang cho large datasets
- **🎨 Media Type Filtering**: Lọc theo loại media (image/audio/video)
- **👥 Email Filtering**: Lọc theo creator email
- **📋 Batch Operations**: Xử lý nhiều resources cùng lúc
- **⚙️ Environment Management**: Support dev/production environments

---

## 🚀 Quick Start

### 📋 Prerequisites

- **Python 3.8+**
- **pip** package manager
- **Network access** to HG Media APIs

### ⚡ Installation

```bash
# Clone repository
git clone <repository-url>
cd hg-media-api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Run the service
python main.py
```

### 🎉 Verify Installation

```bash
# Health check
curl http://localhost:8000/health

# Browse interactive docs
open http://localhost:8000/docs
```

Expected health response:
```json
{
  "status": "healthy",
  "message": "Authentication successful", 
  "has_token": true
}
```

---

## 🔧 API Reference

### 🌐 Base URL
- **Development**: `http://localhost:8000`
- **Production**: `https://your-production-domain.com`

### 🔑 Authentication
Service tự động xử lý authentication với HG Media Identity Server. Không cần manual token management.

### 📚 Core Endpoints

#### `POST /api/v1/find-editing-by-stock-link`

**Tìm editing projects từ HG Stock admin link**

```http
POST /api/v1/find-editing-by-stock-link
Content-Type: application/json

{
  "stock_link": "https://stock-admin.hgmedia.dev/admin/resource/detail/00000000-0000-0000-0000-000000000000/image/grid/de67fd27-68a3-4da3-a789-5cc1cc3c3f8a/0"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Found 22 projects using resource HGFI8364379774AA480383F00B3FC2D3EFC1",
  "data": {
    "resource_code": "HGFI8364379774AA480383F00B3FC2D3EFC1",
    "stock_info": {
      "mediaType": 0,
      "code": "HGFI8364379774AA480383F00B3FC2D3EFC1",
      "projectName": null,
      "fileAdminLink": "https://stock-admin.hgmedia.dev/admin/resource/detail/...",
      "createdDate": "2025-09-18T06:47:35.3725319",
      "email": "thaohp@hgmedia.vn"
    },
    "editing_codes": [
      "HGED0F52D06E71004444BAE0568...",
      "HGED5D2F282316D54A3890B859..."
    ],
    "total_projects": 22
  }
}
```

#### `POST /api/v1/find-editing-by-resource-code`

**Tìm editing projects bằng resource code**

```http
POST /api/v1/find-editing-by-resource-code?resource_code=HGFI123...&include_details=true
```

#### `GET /api/v1/stock-resources`

**Liệt kê stock resources với filtering**

```http
GET /api/v1/stock-resources?page=1&size=10&media_types=0,1,2&emails=designer@hgmedia.vn
```

#### `GET /api/v1/editing-project/{editing_code}`

**Chi tiết editing project**

```http
GET /api/v1/editing-project/HGED5D2F282316D54A3890B859B98E725C68?user_id=user123
```

#### `GET /api/v1/health`

**Health check endpoint**

```http
GET /api/v1/health
```

### 📊 Response Format

**Success Response:**
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": { /* response data */ }
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Error description",
  "details": "Additional error details"
}
```

---

## 💡 Examples

### 🎨 Python Client Example

```python
import httpx
import asyncio

async def find_editing_projects(stock_link):
    """Find editing projects from stock link"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/find-editing-by-stock-link",
            json={"stock_link": stock_link}
        )
        return response.json()

# Usage
async def main():
    stock_link = "https://stock-admin.hgmedia.dev/admin/resource/detail/..."
    result = await find_editing_projects(stock_link)
    
    if result["success"]:
        data = result["data"]
        print(f"Resource: {data['resource_code']}")
        print(f"Found {data['total_projects']} projects")
        for code in data["editing_codes"]:
            print(f"  - {code}")
    else:
        print(f"Error: {result['message']}")

# Run
asyncio.run(main())
```

### 🌐 JavaScript/Node.js Example

```javascript
const axios = require('axios');

async function findEditingProjects(stockLink) {
  try {
    const response = await axios.post(
      'http://localhost:8000/api/v1/find-editing-by-stock-link',
      { stock_link: stockLink }
    );
    
    if (response.data.success) {
      const { resource_code, total_projects, editing_codes } = response.data.data;
      console.log(`Resource: ${resource_code}`);
      console.log(`Found ${total_projects} projects:`);
      editing_codes.forEach(code => console.log(`  - ${code}`));
    } else {
      console.error('Error:', response.data.message);
    }
  } catch (error) {
    console.error('Request failed:', error.message);
  }
}

// Usage
const stockLink = "https://stock-admin.hgmedia.dev/admin/resource/detail/...";
findEditingProjects(stockLink);
```

### 🔧 curl Examples

```bash
# Basic stock link search
curl -X POST "http://localhost:8000/api/v1/find-editing-by-stock-link" \
  -H "Content-Type: application/json" \
  -d '{"stock_link": "https://stock-admin.hgmedia.dev/admin/resource/detail/00000000-0000-0000-0000-000000000000/image/grid/de67fd27-68a3-4da3-a789-5cc1cc3c3f8a/0"}'

# Resource code search with details
curl "http://localhost:8000/api/v1/find-editing-by-resource-code?resource_code=HGFI8364379774AA480383F00B3FC2D3EFC1&include_details=true"

# List stock resources with filtering
curl "http://localhost:8000/api/v1/stock-resources?page=1&size=10&media_types=0&emails=designer@hgmedia.vn"

# Health check
curl "http://localhost:8000/api/v1/health"
```

---

## ⚙️ Configuration

### 🔧 Environment Variables

Create `.env` file from template:

```bash
cp .env.example .env
```

**Available Settings:**

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `ENVIRONMENT` | Runtime environment | `development` | No |
| `AUTH_URL` | HG Media Identity Server URL | `https://accounts.hgmedia.app` | No |
| `STOCK_API_URL` | HG Media Stock API URL | `https://stock-api.hgmedia.app` | No |
| `EDITING_API_URL` | HG Media Editing System URL | `https://bientap.hg.media` | No |
| `CLIENT_ID` | OAuth2 Client ID | `ai-client` | No |
| `CLIENT_SECRET` | OAuth2 Client Secret | `3944a3bd-ce0e-5406-05af-300c0d8469fb

` | No |
| `SCOPE` | OAuth2 Scope | `ai-integration-scope` | No |
| `TIMEOUT_SECONDS` | API request timeout | `30` | No |
| `PAGE_SIZE` | Default pagination size | `100` | No |

### 🏭 Production Configuration

```bash
# Production settings
ENVIRONMENT=production
PROD_AUTH_URL=https://accounts.hgmedia.app
PROD_STOCK_API_URL=https://stock-api.hgmedia.app
PROD_CLIENT_ID=your_production_client_id
PROD_CLIENT_SECRET=your_production_client_secret

# Security settings
ALLOWED_HOSTS=your-domain.com,api.your-domain.com
CORS_ORIGINS=https://your-frontend.com
```

---

## 🔍 Troubleshooting

### ❌ Common Issues

#### **Authentication Failed**
```
Error: "Authentication failed: Invalid client credentials"
```
**Solutions:**
- Verify `CLIENT_ID` and `CLIENT_SECRET` in `.env`
- Check network connectivity to `accounts.hgmedia.dev`
- Ensure OAuth2 credentials are valid for current environment

#### **Resource Not Found**
```
Error: "Resource not found in Stock API"
```
**Solutions:**
- Verify stock link format is correct
- Check if resource exists by browsing `/api/v1/stock-resources`
- Ensure you have access permissions to the resource

#### **Module Import Errors**
```
ModuleNotFoundError: No module named 'utils.link_parser'
```
**Solutions:**
- Ensure all directories have `__init__.py` files
- Verify Python path includes project root
- Run `python setup_project.py` to create structure

#### **No Editing Projects Found**
```
Message: "Found 0 projects using resource HGFI..."
```
**Solutions:**
- Resource might not be used in any editing projects yet
- Verify resource code matches exactly (case-sensitive)
- Check if editing projects are accessible

### 🐛 Debug Mode

Enable detailed logging:

```bash
# Set environment variable
export LOG_LEVEL=DEBUG

# Or modify main.py
logging.basicConfig(level=logging.DEBUG)

# Run with debug
python main.py
```

### 📊 Performance Monitoring

Monitor key metrics:

```python
# Check authentication status
GET /api/v1/health

# Monitor response times
curl -w "@curl-format.txt" -s -o /dev/null http://localhost:8000/api/v1/health

# Check memory usage
ps aux | grep python
```

---

## 🚀 Deployment

### 🐳 Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build and run:**

```bash
# Build image
docker build -t hg-media-api .

# Run container
docker run -d \
  --name hg-media-api \
  -p 8000:8000 \
  --env-file .env \
  hg-media-api

# Check logs
docker logs hg-media-api
```

### 🔧 Systemd Service

```ini
# /etc/systemd/system/hg-media-api.service
[Unit]
Description=HG Media API Integration Service
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/hg-media-api
Environment=PATH=/opt/hg-media-api/venv/bin
ExecStart=/opt/hg-media-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

**Deploy:**

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable hg-media-api
sudo systemctl start hg-media-api

# Check status
sudo systemctl status hg-media-api
```

### ☁️ Cloud Deployment

**Heroku:**

```yaml
# Procfile
web: uvicorn main:app --host=0.0.0.0 --port=${PORT:-5000}
```

**Railway:**

```yaml
# railway.json
{
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "uvicorn main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/api/v1/health"
  }
}
```

---

## 🔒 Security Considerations

### 🛡️ Production Security

- **Environment Variables**: Never commit secrets to version control
- **HTTPS Only**: Use TLS encryption for all API communications
- **Rate Limiting**: Implement request rate limiting
- **CORS**: Configure proper CORS origins
- **Input Validation**: All inputs are validated via Pydantic models

### 🔐 Authentication Security

- **Token Management**: Automatic token refresh with safety buffers
- **Client Credentials**: Secure OAuth2 client credentials flow
- **Secret Storage**: Use secure secret management systems

### 📝 Security Headers

```python
# Add security middleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["api.your-domain.com"])
app.add_middleware(CORSMiddleware, allow_origins=["https://your-frontend.com"])
```

---

## 📊 Performance & Scalability

### ⚡ Performance Optimizations

- **Async/Await**: Non-blocking I/O operations
- **Connection Pooling**: Efficient HTTP client reuse
- **Token Caching**: Minimize authentication requests
- **Pagination**: Handle large datasets efficiently

### 📈 Scalability Considerations

- **Horizontal Scaling**: Stateless design allows multiple instances
- **Load Balancing**: Distribute requests across instances
- **Caching**: Implement Redis for resource metadata
- **Database**: Consider caching frequently accessed data

### 🎯 Performance Monitoring

```python
# Add timing middleware
import time
from fastapi import Request

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

---

## 🛠️ Development

### 🔧 Development Setup

```bash
# Clone repository
git clone <repository-url>
cd hg-media-api

# Setup development environment
python -m venv venv
source venv/bin/activate

# Install development dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # If available

# Setup pre-commit hooks
pre-commit install

# Run development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 🧪 Testing

```bash
# Run test suite
pytest

# Run with coverage
pytest --cov=.

# Run specific tests
pytest tests/test_api.py

# Integration testing
python test_api.py
```

### 📝 Code Quality

```bash
# Code formatting
black .

# Linting
flake8 .

# Type checking
mypy .

# Security scanning
bandit -r .
```

### 🔄 Development Workflow

1. **Create Feature Branch**: `git checkout -b feature/new-feature`
2. **Write Tests**: Add tests for new functionality
3. **Code Implementation**: Implement feature with proper error handling
4. **Code Review**: Run quality checks and peer review
5. **Integration Testing**: Test against real HG Media APIs
6. **Documentation**: Update README and API docs
7. **Merge**: Merge to main branch after approval

---

## 🤝 Contributing

### 🎯 Contribution Guidelines

1. **Fork Repository**: Create personal fork
2. **Create Branch**: `feature/your-feature-name`
3. **Follow Standards**: 
   - Python PEP 8 style guide
   - Type hints for all functions
   - Comprehensive error handling
   - Unit tests for new features
4. **Update Documentation**: README and docstrings
5. **Submit PR**: Include description and testing notes

### 📋 Code Standards

```python
# Example of proper code style
async def find_editing_projects(
    resource_code: str,
    include_details: bool = False,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Find editing projects using a resource code.
    
    Args:
        resource_code: The resource identifier (HGFI/HGFA/HGFV...)
        include_details: Whether to include full project details
        user_id: Optional user ID for project access
        
    Returns:
        Dictionary containing editing codes and metadata
        
    Raises:
        HTTPException: If API request fails
    """
    try:
        # Implementation with proper error handling
        pass
    except Exception as e:
        logger.error(f"Failed to find projects for {resource_code}: {e}")
        raise
```

### 🐛 Bug Reports

Include in bug reports:
- Python version and OS
- Full error traceback
- Steps to reproduce
- Expected vs actual behavior
- Environment configuration

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📞 Support

### 🆘 Getting Help

- **Documentation**: Check this README and `/docs` endpoint
- **Issues**: Create GitHub issue with detailed description
- **Discussions**: Use GitHub Discussions for questions
- **Email**: Contact development team at `dev@hgmedia.vn`

### 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **HG Media Developer Portal**: https://developer.hgmedia.vn
- **API Status Page**: https://status.hgmedia.vn

---

<div align="center">

**Made with ❤️ by HG Media Development Team**

[⬆ Back to Top](#hg-media-api-integration-service)

</div>