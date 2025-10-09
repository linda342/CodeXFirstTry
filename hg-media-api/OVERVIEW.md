# HG Media API Integration Service – Hướng dẫn cho người mới

Tài liệu này tóm tắt cấu trúc mã nguồn, giải thích các thành phần chính và gợi ý
những kiến thức bạn nên tìm hiểu thêm khi mới bắt đầu với dự án.

## 1. Tổng quan dự án

Dịch vụ được xây dựng bằng **FastAPI** với mục tiêu kết nối hệ thống Stock và
Editing của HG Media. Ứng dụng cung cấp các đầu cuối (endpoint) REST để:

- Nhận link quản trị từ Stock, phân tích và tìm ra mã tài nguyên tương ứng.
- Tra cứu xem tài nguyên đang được sử dụng trong những dự án Editing nào.
- Cung cấp các tiện ích liệt kê, lọc tài nguyên và lấy thông tin chi tiết dự án.

### Các thư mục chính

```
hg-media-api/
├── main.py               # Điểm khởi đầu FastAPI
├── config/               # Cấu hình môi trường
├── models/               # Định nghĩa schema (Pydantic)
├── routers/              # Khai báo các endpoint
├── services/             # Tầng dịch vụ gọi tới API bên ngoài
├── utils/                # Hàm tiện ích (vd: phân tích link)
└── requirements.txt      # Danh sách thư viện Python
```

## 2. Dòng chảy xử lý chính

1. **Người dùng gửi yêu cầu** (ví dụ `POST /api/v1/find-editing-by-stock-link`).
2. **Router** nhận request và sử dụng `HGStockLinkParser` trong `utils/` để kiểm
   tra, trích xuất thông tin từ link.
3. **StockService** (trong `services/stock_service.py`) gọi Stock API để tìm
   thông tin tài nguyên (mã code, metadata).
4. **EditingService** (trong `services/editing_service.py`) dùng mã tài nguyên để
   truy vấn hệ thống Editing và lấy danh sách dự án liên quan.
5. **Router** gom kết quả, chuẩn hóa bằng các **schema** trong `models/` rồi trả
   về cho người dùng.

Tất cả các yêu cầu tới dịch vụ bên ngoài đều thông qua `AuthService` để lấy
Access Token hợp lệ.

## 3. Những file quan trọng

| File | Vai trò chính |
| --- | --- |
| `main.py` | Khởi tạo ứng dụng FastAPI, cấu hình middleware, đăng ký router và kiểm tra sức khỏe hệ thống khi khởi động. |
| `config/settings.py` | Sử dụng `pydantic-settings` để quản lý biến môi trường (URL hệ thống, thông tin OAuth2, timeout, cấu hình production). |
| `routers/api_router.py` | Chứa các endpoint chính như tìm dự án theo link hoặc mã tài nguyên, liệt kê tài nguyên Stock, kiểm tra sức khỏe, … |
| `services/auth_service.py` | Quản lý vòng đời Access Token (lấy, làm mới, cache token). |
| `services/stock_service.py` | Làm việc với Stock API: tìm kiếm tài nguyên, lọc theo ngày, ước lượng/paginate kết quả. |
| `services/editing_service.py` | Gọi Editing API: tìm dự án theo mã tài nguyên, lấy chi tiết từng dự án, xử lý batch. |
| `models/schemas.py` | Định nghĩa các lớp Pydantic cho request/response giúp đảm bảo dữ liệu nhất quán. |
| `utils/link_parser.py` | Hàm tiện ích để kiểm tra và trích xuất thông tin từ link Stock admin. |

## 4. Mối liên hệ giữa các tầng

```
Client → Routers → Services → (AuthService → HG APIs) → Routers → Client
```

- **Routers** tập trung vào logic nhận tham số, kiểm tra lỗi, và ghép dữ liệu trả
  về.
- **Services** đóng vai trò giao tiếp với hệ thống bên ngoài và xử lý dữ liệu
  thô. Việc tách tầng giúp dễ bảo trì và test.
- **Models** đảm bảo dữ liệu ở mỗi bước đều được kiểm soát kiểu và cấu trúc.

## 5. Những điều quan trọng cần lưu ý

- **Bảo mật**: Không commit trực tiếp `client_secret` thật vào repo. Hãy sử dụng
  `.env` và biến môi trường khi triển khai thực tế.
- **Timeout & retry**: `settings` định nghĩa thời gian chờ và số lần retry –
  quan trọng khi hệ thống bên ngoài phản hồi chậm.
- **Giới hạn dữ liệu lớn**: Các endpoint đã được tối ưu để xử lý kết quả lớn với
  phân trang hoặc giới hạn số lượng trả về.
- **Ghi log**: Các service và router đều ghi log chi tiết (`logging`) giúp theo
  dõi luồng xử lý và debug.

## 6. Gợi ý học tập tiếp theo

1. **FastAPI căn bản**: Hiểu cách khai báo router, dependency, middleware.
2. **Pydantic & Validation**: Tìm hiểu sâu về `BaseModel`, validator để đảm bảo
   dữ liệu hợp lệ.
3. **Async I/O với httpx**: Vì dịch vụ dùng `async/await`, bạn nên nắm vững mô
   hình I/O bất đồng bộ và cách sử dụng `httpx.AsyncClient`.
4. **OAuth2 Client Credentials Flow**: Nắm cơ chế lấy token, refresh và bảo vệ
   thông tin bí mật.
5. **Thiết kế tầng dịch vụ**: Cách tách logic gọi API bên ngoài khỏi router để
   dễ test và tái sử dụng.
6. **Quan sát & Logging**: Học cách cấu hình logging nâng cao, tích hợp với các
   hệ thống giám sát (ELK, Prometheus, …).
7. **Testing**: Xem `test_api.py` để viết thêm test tự động bằng `httpx.AsyncClient`
   hoặc `pytest`.

## 7. Bước tiếp theo nên làm gì?

- Cài đặt môi trường, chạy thử `python main.py` và truy cập `/docs` để làm quen
  với Swagger UI.
- Thử gửi yêu cầu với `curl` hoặc Postman để quan sát log và phản hồi.
- Viết thêm test giả lập phản hồi của Stock/Editing API để hiểu sâu hơn từng
  tầng.

Chúc bạn học tốt và đóng góp hiệu quả cho dự án! ✨
