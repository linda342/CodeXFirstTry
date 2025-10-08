# AI Stock Open API - Phân tích cấu trúc dữ liệu

## 1. Thông tin chung về API

### Môi trường
- **Development**: 
  - Stock API: `https://stock-api.hgmedia.dev`
  - Identity Server: `https://accounts.hgmedia.dev`
- **Production**: 
  - Stock API: `https://stock-api.hgmedia.app`
  - Identity Server: `https://accounts.hgmedia.app`

### Authentication
- **Grant Type**: Client Credentials Flow
- **Scope**: `ai-integration-scope`
- **Client ID**: 
  - Development: `ai-client`
  - Production: [chưa cung cấp]
- **Client Secret**:
  - Development: `e55347ff-6005-cac3-9c2b-ea999b373e97`
  - Production: [chưa cung cấp]

## 2. Endpoint chính: Upload Report

### POST /api/v1/mkt1/upload-report

**Mục đích**: Lấy thông tin tài nguyên được tải lên bởi nhân sự designer MKT1

#### Request Structure
```json
{
  "pageIndex": 1,
  "pageSize": 100,
  "mediaTypes": [0, 1, 2],
  "emails": ["thaohp@hgmedia.vn"]
}
```

#### Request Parameters
| Tham số | Kiểu | Bắt buộc | Mô tả |
|---------|------|----------|--------|
| `pageIndex` | int | Có | Index của trang (bắt đầu từ 1) |
| `pageSize` | int | Có | Số phần tử trên 1 trang |
| `mediaTypes` | array[int] | Không | Lọc theo loại media (null = tất cả) |
| `emails` | array[string] | Không | Lọc theo email nhân sự (null = tất cả) |

#### Media Types
- `0`: Image (HGFI prefix)
- `1`: Audio (HGFA prefix) 
- `2`: Video (HGFV prefix)

## 3. Cấu trúc dữ liệu Response

### Response Object Structure
```json
{
  "mediaType": 0,
  "code": "HGFVEC9ACA5692044B4FB2B6A497183C4776",
  "projectName": null,
  "fileAdminLink": "https://stock-admin.hgmedia.dev/admin/resource/detail/[guid]/[type]/grid/[id]/0",
  "createdDate": "2025-09-18T06:47:46.7444752",
  "email": "thaohp@hgmedia.vn"
}
```

### Các trường dữ liệu
| Trường | Kiểu | Mô tả |
|--------|------|--------|
| `mediaType` | int | Loại tài nguyên (0=image, 1=audio, 2=video) |
| `code` | string | Mã định danh duy nhất của file trên Stock |
| `projectName` | string/null | Tên dự án (hiện tại đều là null) |
| `fileAdminLink` | string | URL đầy đủ đến file trên trang admin |
| `createdDate` | datetime | Thời gian tải lên (ISO-8601 UTC) |
| `email` | string | Email của nhân sự đã tải lên |

## 4. Phân tích dữ liệu mẫu

### Thống kê từ dữ liệu hiện tại (100 records)
- **Tổng số files**: 100
- **Theo loại media**:
  - Images (mediaType=0): ~65 files
  - Audio (mediaType=1): ~10 files  
  - Videos (mediaType=2): ~25 files
- **Tất cả files** đều được upload bởi: `thaohp@hgmedia.vn`
- **Khoảng thời gian**: Từ 2025-08-19 đến 2025-09-18
- **Project**: Tất cả đều có `projectName: null`

### Mẫu Code Format
- **Images**: `HGFI` + 32 ký tự hex
- **Audio**: `HGFA` + 32 ký tự hex
- **Video**: `HGFV` + 32 ký tự hex

### URL Pattern cho Admin Link
```
https://stock-admin.hgmedia.dev/admin/resource/detail/
00000000-0000-0000-0000-000000000000/
{media_type_name}/grid/{unique_id}/0
```

Với `{media_type_name}`:
- `image` cho mediaType = 0
- `audio` cho mediaType = 1  
- `video` cho mediaType = 2

## 5. Error Codes

| Code | Mô tả |
|------|--------|
| 400 | Bad Request - Sai định dạng dữ liệu |
| 401 | Unauthorized - Không có token hợp lệ |
| 403 | Forbidden - Không có quyền truy cập |
| 404 | Not Found - Không tìm thấy tài nguyên |
| 429 | Too Many Requests - Vượt quá giới hạn |
| 5xx | Server Error - Lỗi hệ thống |

## 6. Headers bắt buộc

```
Content-Type: application/json
Authorization: Bearer {access_token}
X-Time-Zone: Asia/Bangkok
```

## 7. Token Management

### Sample Token Response
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIs...",
  "expires_in": 3600,
  "token_type": "Bearer", 
  "scope": "ai-integration-scope"
}
```

### Token có thời hạn 1 giờ (3600 giây)

## 8. Data Format Standards

- **DateTime**: ISO-8601 với timezone UTC
- **Encoding**: UTF-8
- **Date Example**: `"2002-11-04T08:05:03Z"`

## 9. Pagination

- Sử dụng `pageIndex` (bắt đầu từ 1) và `pageSize`
- Recommend `pageSize: 100` cho hiệu suất tối ưu
- API hỗ trợ lọc theo `mediaTypes` và `emails` arrays


