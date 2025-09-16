# 🚀 YouTube CTR Tracker - Installation & Testing Guide

## 📋 Checklist trước khi test

### 1. Chuẩn bị Icons
Tạo folder `icons/` và tải 3 files icon:
- `icon16.png` (16x16px)
- `icon48.png` (48x48px) 
- `icon128.png` (128x128px)

**Hoặc tạo nhanh bằng code:**
```javascript
// Chạy trong console browser để tạo icon nhanh
const canvas = document.createElement('canvas');
const ctx = canvas.getContext('2d');
canvas.width = 128;
canvas.height = 128;

// Background
ctx.fillStyle = '#3498db';
ctx.fillRect(0, 0, 128, 128);

// Text
ctx.fillStyle = 'white';
ctx.font = 'bold 32px Arial';
ctx.textAlign = 'center';
ctx.fillText('CTR', 64, 45);
ctx.fillText('📊', 64, 85);

// Download
const link = document.createElement('a');
link.download = 'icon128.png';
link.href = canvas.toDataURL();
link.click();
```

### 2. Kiểm tra cấu trúc thư mục
```
youtube-ctr-extension/
├── manifest.json ✅
├── popup.html ✅
├── popup.js ✅
├── content.js ✅
├── background.js ✅
├── styles.css ✅
└── icons/
    ├── icon16.png ⚠️ (cần tạo)
    ├── icon48.png ⚠️ (cần tạo)
    └── icon128.png ⚠️ (cần tạo)
```

## 🔧 Cài đặt Extension

### Bước 1: Load Extension
1. Mở Chrome và vào `chrome://extensions/`
2. Bật **Developer mode** (góc trên bên phải)
3. Click **"Load unpacked"**
4. Chọn folder `youtube-ctr-extension`
5. Extension sẽ xuất hiện trong danh sách

### Bước 2: Kiểm tra cài đặt
- ✅ Extension hiển thị trong toolbar
- ✅ Click vào icon hiển thị popup
- ✅ Không có error trong console

## 🧪 Testing Extension

### Test 1: Kiểm tra Popup
1. Click vào extension icon
2. Kiểm tra:
   - ✅ Popup hiển thị đẹp
   - ✅ Status hiển thị "Please go to YouTube Studio first"
   - ✅ Button "Extract CTR Data" bị disable

### Test 2: Test trên YouTube Studio
1. Đi tới `https://studio.youtube.com`
2. Đăng nhập vào tài khoản YouTube
3. Vào **Analytics** → **Overview** hoặc **Content**
4. Click extension icon
5. Kiểm tra:
   - ✅ Status hiển thị "Ready - YouTube Studio detected"
   - ✅ Button "Extract CTR Data" được enable

### Test 3: Extract CTR Data
1. Ở trang YouTube Studio Analytics
2. Click **"Extract CTR Data"**
3. Đợi 3-5 giây
4. Kiểm tra:
   - ✅ Button chuyển thành "🔄 Extracting..."
   - ✅ Sau đó hiển thị dữ liệu hoặc thông báo không tìm thấy

### Test 4: Kiểm tra Console (Advanced)
1. Mở DevTools (`F12`)
2. Vào tab **Console**
3. Kiểm tra messages:
   - ✅ "YouTube CTR Tracker: Content script loaded"
   - ✅ "Starting YouTube Studio monitoring..."
   - ✅ Không có error đỏ

## 🐛 Troubleshooting

### Lỗi thường gặp:

#### 1. Extension không load được
```
Lỗi: "Manifest file is missing or unreadable"
Fix: Kiểm tra file manifest.json có đúng format JSON không
```

#### 2. Content script không chạy
```
Lỗi: Không thấy message trong console
Fix: 
- Refresh trang YouTube Studio
- Kiểm tra permissions trong manifest.json
- Kiểm tra URL pattern matching
```

#### 3. Popup không hiển thị
```
Fix:
- Kiểm tra popup.html syntax
- Kiểm tra console có error không
- Restart extension
```

#### 4. Không extract được data
```
Có thể do:
- YouTube thay đổi DOM structure
- CTR không hiển thị ở trang hiện tại
- Cần đợi page load xong
```

## 🔧 Debugging Tools

### 1. Extension Developer Tools
```
chrome://extensions/ → Click "Details" → "Inspect views: popup"
```

### 2. Content Script Debugging
```
F12 trong YouTube Studio → Console tab
Kiểm tra messages từ content.js
```

### 3. Background Script Debugging
```
chrome://extensions/ → Click "Details" → "Inspect views: service worker"
```

### 4. Storage Inspector
```javascript
// Chạy trong popup console
chrome.storage.local.get(null, console.log);
```

## 📊 Test Data Examples

CTR data thường xuất hiện ở:
- **YouTube Studio Analytics Dashboard**
- **Individual Video Analytics** 
- **Channel Analytics Overview**
- **Content Tab** với performance metrics

Format CTR thường thấy:
- "Click-through rate: 4.2%"
- "CTR: 3.1%"
- "4.5% CTR"
- Table cells với giá trị % kèm label CTR

## 🚀 Next Steps

Sau khi test thành công:

1. **Improve Data Detection**
   - Thêm nhiều pattern matching
   - Handle thêm UI layouts của YouTube

2. **Add Features**
   - Historical tracking
   - Data visualization
   - Export to CSV/Excel

3. **Production Ready**
   - Error handling tốt hơn
   - User feedback
   - Auto-update detection

4. **Submit to Chrome Web Store**
   - Tạo tài khoản developer
   - Package extension
   - Submit for review

## 💡 Tips cho Development

- Sử dụng `console.log()` nhiều để debug
- Test trên nhiều videos/channels khác nhau
- YouTube UI thay đổi thường xuyên → cần flexible selectors
- Backup data thường xuyên khi develop
- Test trên incognito mode để tránh cache issues

---

**Chúc bạn success với extension! 🎉**