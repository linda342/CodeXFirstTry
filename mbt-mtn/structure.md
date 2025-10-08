# Báo Cáo API Editing System Detail

## Thông Tin Cơ Bản

**Endpoint:** `POST /api/v1/editing/system/detail`  
**Base URL:** `https://bientap.hg.media`  
**Method:** POST  
**Content-Type:** application/json

## Mục Đích

API này cho phép truy xuất thông tin chi tiết về một dự án biên tập (editing project) thông qua mã biên tập (editing code). Kết quả trả về bao gồm metadata của project và danh sách đầy đủ các tài nguyên media (audio, video, hình ảnh, nội dung generated) được sử dụng trong dự án.

## Request

### Parameters

| Tham số | Kiểu | Bắt buộc | Mô tả |
|---------|------|----------|-------|
| `fileName` | string | ✅ | Mã biên tập (Editing ID) |
| `userId` | string | ❌ | ID người dùng (có thể để trống) |

### Request Example

```bash
curl --location 'https://bientap.hg.media/api/v1/editing/system/detail' \
--header 'Content-Type: application/json' \
--data '{
  "fileName": "HGED5D2F282316D54A3890B859B98E725C68",
  "userId": ""
}'
```

## Response Structure

### Response Overview

Response trả về object chứa 3 phần chính:

1. **metadata** - Thông tin tổng quan về project
2. **statistics** - Thống kê tài nguyên
3. **resources** - Chi tiết từng loại tài nguyên
4. **raw_data** - Dữ liệu thô của editing project

### 1. Metadata

```json
{
  "metadata": {
    "filename": "HGED5D2F282316D54A3890B859B98E725C68",
    "title": "sleep 5 9 3",
    "description": null,
    "duration_seconds": 1961.7598,
    "duration_formatted": "32:41",
    "editing_software": 0,
    "resource_type": 0,
    "extracted_at": "2025-09-11T16:12:14.679235"
  }
}
```

| Field | Kiểu | Mô tả |
|-------|------|-------|
| `filename` | string | Mã biên tập |
| `title` | string | Tên project |
| `description` | string/null | Mô tả project |
| `duration_seconds` | float | Thời lượng (giây) |
| `duration_formatted` | string | Thời lượng định dạng MM:SS |
| `editing_software` | int | Loại phần mềm biên tập |
| `resource_type` | int | Loại tài nguyên chính |
| `extracted_at` | datetime | Thời gian trích xuất |

### 2. Statistics

```json
{
  "statistics": {
    "total_resources": 194,
    "audio_count": 5,
    "video_count": 124,
    "image_count": 1,
    "generated_count": 64
  }
}
```

### 3. Resources Detail

#### 3.1 Audio Resources

```json
{
  "audio": [
    {
      "title": "Oceanic-Drift_HGFA1C6C876C7446425F8F43EFF6F299C3F6.mp3",
      "startTime": 0.0,
      "endTime": 393.292,
      "inPointTime": 0.0,
      "outPointTime": 393.29290000000003,
      "resourceFileId": "HGFA1C6C876C7446425F8F43EFF6F299C3F6",
      "isProvenOrigin": true,
      "originType": 0
    }
  ]
}
```

#### 3.2 Video Resources

```json
{
  "video": [
    {
      "title": "thaonp-4-9-2025_HGFV929EBDAD398D4C8A9674D2AE1DB5BC88_c891b287.mp4",
      "startTime": 0.0,
      "endTime": 10.043,
      "inPointTime": 0.0,
      "outPointTime": 10.043366,
      "resourceFileId": "HGFV929EBDAD398D4C8A9674D2AE1DB5BC88",
      "isProvenOrigin": true,
      "originType": 0
    }
  ]
}
```

#### 3.3 Image Resources

```json
{
  "image": [
    {
      "title": "Peaceful For Sleep.png",
      "startTime": 0.0,
      "endTime": 1961.759,
      "inPointTime": 3599.9965,
      "outPointTime": 5561.756,
      "resourceFileId": null,
      "isProvenOrigin": false,
      "originType": 3
    }
  ]
}
```

#### 3.4 Generated Resources

```json
{
  "generated": [
    {
      "title": "Gen-4%20Dolly-in%2C%20Soft%20glowing%20waves%20roll%20slowly%20onto%20the%20shore...",
      "startTime": 40.173,
      "endTime": 50.25,
      "inPointTime": 0.0,
      "outPointTime": 10.076733,
      "resourceFileId": null,
      "isProvenOrigin": false,
      "originType": 3
    }
  ]
}
```

### Resource Fields Description

| Field | Kiểu | Mô tả |
|-------|------|-------|
| `title` | string | Tên file tài nguyên |
| `startTime` | float | Thời điểm bắt đầu trong timeline (giây) |
| `endTime` | float | Thời điểm kết thúc trong timeline (giây) |
| `inPointTime` | float | Điểm vào của clip gốc |
| `outPointTime` | float | Điểm ra của clip gốc |
| `resourceFileId` | string/null | **Mã tài nguyên - Key để mapping với Stock API** |
| `isProvenOrigin` | boolean | Có nguồn gốc được chứng minh |
| `originType` | int | Loại nguồn gốc (0: Upload, 3: Generated) |

## Origin Types

| Code | Loại | Mô tả |
|------|------|-------|
| 0 | Upload | Tài nguyên được upload bởi user |
| 3 | Generated | Nội dung được AI tạo sinh |

## Mapping với Stock API

### Quy trình Cross-Reference

1. **Lấy resourceFileId** từ response của Editing System API
2. **Sử dụng resourceFileId** làm filter trong Stock API:

```bash
curl -X POST https://stock-api.hgmedia.dev/api/v1/mkt1/upload-report \
  -H 'Authorization: Bearer {token}' \
  -H 'Content-Type: application/json' \
  -d '{
    "pageIndex": 1,
    "pageSize": 100,
    "mediaTypes": [0, 1, 2],
    "emails": null
  }'
```

3. **Filter kết quả** từ Stock API theo code matching với resourceFileId
4. **Lấy thông tin bổ sung**:
   - Email người tạo
   - Ngày tạo  
   - Project name
   - Link admin

### Ví dụ Mapping

**Từ Editing System:**
```json
{
  "resourceFileId": "HGFA1C6C876C7446425F8F43EFF6F299C3F6",
  "title": "Oceanic-Drift_HGFA1C6C876C7446425F8F43EFF6F299C3F6.mp3"
}
```

**Tìm trong Stock API response:**
```json
{
  "code": "HGFA1C6C876C7446425F8F43EFF6F299C3F6",
  "mediaType": 1,
  "projectName": "Sleep Music Collection",
  "email": "designer@hgmedia.vn",
  "createdDate": "2024-09-01T10:30:00Z",
  "fileAdminLink": "https://admin.hgstock.com/resources/HGFA1C..."
}
```

## Use Cases

### 1. Phân Tích Composition

```markdown
**Project:** sleep 5 9 3 (32:41 phút)
- **Audio tracks:** 5 (chủ yếu nhạc nền Oceanic Drift)
- **Video clips:** 124 (các đoạn video ngắn ~10s mỗi đoạn)  
- **Generated content:** 64 (AI-generated transition effects)
- **Background image:** 1 (Peaceful For Sleep.png)
```

### 2. Resource Audit

- Kiểm tra nguồn gốc tài nguyên (isProvenOrigin)
- Phân biệt nội dung upload vs generated
- Trace back người tạo content qua Stock API

### 3. Timeline Analysis

- Phân tích cấu trúc timeline dự án
- Xác định thứ tự và thời lượng các segment
- Tối ưu hóa workflow biên tập

## Lưu Ý Kỹ Thuật

### 1. Resource File ID Mapping

- **Quan trọng:** `resourceFileId` là key chính để mapping với Stock API
- Resources có `resourceFileId: null` là generated content
- `originType: 0` thường có resourceFileId, `originType: 3` thường null

### 2. Time Management

- `startTime/endTime`: Vị trí trong timeline cuối cùng
- `inPointTime/outPointTime`: Phần được sử dụng từ file gốc
- Đơn vị: giây (float)

### 3. Performance

- Response có thể lớn với projects phức tạp (194 resources trong ví dụ)
- Nên implement pagination nếu cần thiết
- Cache metadata để tránh truy vấn không cần thiết

## Error Handling

**Các lỗi có thể gặp:**

- **400 Bad Request:** fileName không đúng format
- **404 Not Found:** Mã biên tập không tồn tại  
- **500 Internal Server Error:** Lỗi server khi xử lý

**Best Practices:**

- Validate fileName trước khi gửi request
- Implement retry logic cho network errors
- Handle null values trong response data

## Kết Luận

API Editing System Detail cung cấp cái nhìn toàn diện về cấu trúc của một dự án biên tập, cho phép:

- **Audit trail** đầy đủ của project
- **Resource management** hiệu quả
- **Cross-system integration** với Stock API
- **Analytics** về workflow và resource usage

Kết hợp với Stock API, đây là công cụ mạnh mẽ để quản lý và phân tích quy trình sản xuất nội dung tại HGMedia.