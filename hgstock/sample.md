# Postman API Commands - HG Media Stock

## 1. Lấy Access Token

### POST Request Configuration

**URL:** `https://accounts.hgmedia.dev/connect/token`

**Method:** `POST`

**Headers:**
```
Content-Type: application/x-www-form-urlencoded
```

**Body Type:** `x-www-form-urlencoded`

**Body Parameters:**
```
grant_type: client_credentials
client_id: ai-client
client_secret: e55347ff-6005-cac3-9c2b-ea999b373e97
scope: ai-integration-scope
```

### Postman Setup Steps:

1. **Tạo request mới:**
   - Click "New" → "Request"
   - Đặt tên: "Get Access Token"
   - Chọn collection hoặc tạo mới

2. **Cấu hình request:**
   - Method: `POST`
   - URL: `https://accounts.hgmedia.dev/connect/token`

3. **Cấu hình Headers:**
   - Key: `Content-Type`, Value: `application/x-www-form-urlencoded`

4. **Cấu hình Body:**
   - Chọn tab "Body"
   - Chọn "x-www-form-urlencoded"
   - Thêm các key-value:
     ```
     grant_type | client_credentials
     client_id | ai-client
     client_secret | e55347ff-6005-cac3-9c2b-ea999b373e97
     scope | ai-integration-scope
     ```

5. **Response mong đợi:**
   ```json
   {
     "access_token": "eyJhbGciOiJSUzI1NiIs...",
     "expires_in": 3600,
     "token_type": "Bearer",
     "scope": "ai-integration-scope"
   }
   ```

---

## 2. Lấy dữ liệu Upload Report

### POST Request Configuration

**URL:** `https://stock-api.hgmedia.dev/api/v1/mkt1/upload-report`

**Method:** `POST`

**Headers:**
```
Content-Type: application/json
Authorization: Bearer {{access_token}}
X-Time-Zone: Asia/Bangkok
```

**Body Type:** `raw (JSON)`

**Body:**
```json
{
  "pageIndex": 1,
  "pageSize": 10,
  "mediaTypes": [0, 1, 2],
  "emails": ["thaohp@hgmedia.vn"]
}
```

### Postman Setup Steps:

1. **Tạo request mới:**
   - Click "New" → "Request"
   - Đặt tên: "Get Upload Report"
   - Chọn collection

2. **Cấu hình request:**
   - Method: `POST`
   - URL: `https://stock-api.hgmedia.dev/api/v1/mkt1/upload-report`

3. **Cấu hình Headers:**
   ```
   Content-Type: application/json
   Authorization: Bearer {{access_token}}
   X-Time-Zone: Asia/Bangkok
   ```

4. **Cấu hình Body:**
   - Chọn tab "Body"
   - Chọn "raw" và format "JSON"
   - Paste JSON body ở trên

---

## 3. Thiết lập Environment Variables (Khuyến nghị)

### Tạo Environment cho Development:

1. **Click vào Settings (⚙️) → Manage Environments**
2. **Add Environment → Đặt tên "HG Media Dev"**
3. **Thêm các variables:**
   ```
   Variable Name: auth_url
   Initial Value: https://accounts.hgmedia.dev
   Current Value: https://accounts.hgmedia.dev
   
   Variable Name: api_url
   Initial Value: https://stock-api.hgmedia.dev
   Current Value: https://stock-api.hgmedia.dev
   
   Variable Name: client_id
   Initial Value: ai-client
   Current Value: ai-client
   
   Variable Name: client_secret
   Initial Value: e55347ff-6005-cac3-9c2b-ea999b373e97
   Current Value: e55347ff-6005-cac3-9c2b-ea999b373e97
   
   Variable Name: scope
   Initial Value: ai-integration-scope
   Current Value: ai-integration-scope
   
   Variable Name: access_token
   Initial Value: [để trống]
   Current Value: [để trống]
   ```

### Cập nhật requests với Environment Variables:

**Request 1 - Get Access Token:**
- URL: `{{auth_url}}/connect/token`
- Body parameters sử dụng variables:
  ```
  grant_type | client_credentials
  client_id | {{client_id}}
  client_secret | {{client_secret}}
  scope | {{scope}}
  ```

**Request 2 - Get Upload Report:**
- URL: `{{api_url}}/api/v1/mkt1/upload-report`
- Authorization header: `Bearer {{access_token}}`

---

## 4. Tự động lưu Access Token

### Tests Script cho request "Get Access Token":

1. **Vào tab "Tests" của request Get Access Token**
2. **Thêm script sau:**

```javascript
// Kiểm tra response thành công
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Response has access_token", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.access_token).to.exist;
});

// Tự động lưu access_token vào environment
if (pm.response.code === 200) {
    var jsonData = pm.response.json();
    pm.environment.set("access_token", jsonData.access_token);
    console.log("Access token saved to environment");
}
```

---

## 5. Workflow thực thi

### Bước 1: Chạy Get Access Token
1. Chọn environment "HG Media Dev"
2. Chạy request "Get Access Token"
3. Kiểm tra token đã được lưu vào environment variable

### Bước 2: Chạy Get Upload Report
1. Đảm bảo đang sử dụng cùng environment
2. Chạy request "Get Upload Report"
3. Token sẽ tự động được sử dụng từ environment

### Các tham số có thể thay đổi trong Body:

**pageSize:** Số lượng records muốn lấy (tối đa khuyến nghị: 100)
```json
"pageSize": 50
```

**mediaTypes:** Lọc theo loại media
```json
"mediaTypes": [0]        // Chỉ images
"mediaTypes": [1]        // Chỉ audio  
"mediaTypes": [2]        // Chỉ videos
"mediaTypes": [0,1,2]    // Tất cả
```

**emails:** Lọc theo email cụ thể
```json
"emails": ["thaohp@hgmedia.vn"]           // Email cụ thể
"emails": null                            // Tất cả emails
```

**pageIndex:** Phân trang
```json
"pageIndex": 1   // Trang đầu
"pageIndex": 2   // Trang thứ 2
```

---

## 6. Response Sample

```json
[
  {
    "mediaType": 2,
    "code": "HGFVEC9ACA5692044B4FB2B6A497183C4776",
    "projectName": null,
    "fileAdminLink": "https://stock-admin.hgmedia.dev/admin/resource/detail/00000000-0000-0000-0000-000000000000/video/grid/8fd29b7c-1cde-43e2-b5a2-9d37f0b4b673/0",
    "createdDate": "2025-09-18T06:47:46.7444752",
    "email": "thaohp@hgmedia.vn"
  },
  {
    "mediaType": 0,
    "code": "HGFI8364379774AA480383F00B3FC2D3EFC1",
    "projectName": null,
    "fileAdminLink": "https://stock-admin.hgmedia.dev/admin/resource/detail/00000000-0000-0000-0000-000000000000/image/grid/de67fd27-68a3-4da3-a789-5cc1cc3c3f8a/0",
    "createdDate": "2025-09-18T06:47:35.3725319",
    "email": "thaohp@hgmedia.vn"
  }
]
```