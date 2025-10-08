# 🚀 HG Media Integration System

<div align="center">

**Hệ thống tích hợp tra cứu mối liên kết giữa tài nguyên Stock và dự án Editing của HG Media**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18.0+-61dafb.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-4.0+-3178c6.svg)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-005571.svg)](https://fastapi.tiangolo.com/)

</div>

## 📋 Tổng quan dự án

Đây là hệ thống tích hợp HG Media bao gồm:

- **🔧 Backend API** (`hg-media-api/`): RESTful API service để tra cứu mối liên kết giữa Stock và Editing
- **💻 Frontend** (`hg-media-frontend/`): React TypeScript ứng dụng web để tương tác với API
- **🛠️ Tools & Scripts**: Các công cụ hỗ trợ và tài liệu liên quan

## 🏗️ Kiến trúc hệ thống

```
┌─────────────────────────────────────────────────────────┐
│                    HG Media Integration System          │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │   Frontend  │  │     API     │  │   HG Media APIs │  │
│  │   React     │◄─┤  FastAPI    │◄─┤                 │  │
│  │ TypeScript  │  │   Python    │  │ • Stock API     │  │
│  │             │  │             │  │ • Editing API   │  │
│  └─────────────┘  └─────────────┘  │ • Identity API  │  │
└─────────────────────────────────────┘ └─────────────────┘
```

## 🚀 Cài đặt nhanh

### 1. Chuẩn bị môi trường

```bash
# Cài đặt Python 3.8+
python --version

# Cài đặt Node.js 16+
node --version

# Cài đặt Git
git --version
```

### 2. Khởi chạy Backend API

```bash
cd hg-media-api/

# Tạo môi trường ảo
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Cài đặt dependencies
pip install -r requirements.txt

# Sao chép file cấu hình
cp .env.example .env
# Chỉnh sửa .env với thông tin HG Media APIs

# Chạy API server
python main.py
```

**Truy cập API docs**: http://localhost:8000/docs

### 3. Khởi chạy Frontend

```bash
cd hg-media-frontend/

# Cài đặt dependencies
npm install

# Sao chép file cấu hình
cp .env.example .env
# Chỉnh sửa .env với API URL

# Chạy ứng dụng
npm start
```

**Truy cập ứng dụng**: http://localhost:3000

## 📚 Tài liệu chi tiết

- **[Backend API](./hg-media-api/README.md)**: Tài liệu đầy đủ về HG Media API Integration Service
- **[Frontend](./hg-media-frontend/README.md)**: Hướng dẫn setup và phát triển frontend

## 🔧 Các công cụ hỗ trợ

- **`mtbcheck.py`**: Script kiểm tra MTB data
- **`QLK.py`**: Script xử lý QLK data
- **`video_data.json`**: Dữ liệu video mẫu
- **Tài liệu HTML**: Workflow và thiết kế hệ thống

## 🤝 Đóng góp

1. Fork dự án
2. Tạo feature branch: `git checkout -b feature/AmazingFeature`
3. Commit changes: `git commit -m 'Add some AmazingFeature'`
4. Push to branch: `git push origin feature/AmazingFeature`
5. Tạo Pull Request

## 📄 Giấy phép

Dự án này được phân phối dưới giấy phép MIT - xem file [LICENSE](LICENSE) để biết thêm chi tiết.

---

<div align="center">

**Được phát triển bởi HG Media Development Team**

[📧 Liên hệ](mailto:dev@hgmedia.vn) • [🐛 Báo lỗi](https://github.com/hgmedia/integration-system/issues) • [📖 Wiki](https://github.com/hgmedia/integration-system/wiki)

</div>
