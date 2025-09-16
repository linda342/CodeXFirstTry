import requests
import json
from datetime import datetime
from typing import List, Dict, Optional
import os

class VideoAPIClient:
    def __init__(self, base_url: str, auth_token: str):
        """
        Khởi tạo client để kết nối với Video API
        
        Args:
            base_url: URL cơ sở của API
            auth_token: Bearer token để xác thực
        """
        self.base_url = base_url
        self.auth_token = auth_token
        self.headers = {
            'accept': '*/*',
            'Authorization': f'Bearer {auth_token}',
            'Content-Type': 'application/json'
        }
        self.cached_data = None
        
    def search_videos(self, page_index: int = 1, page_size: int = 100) -> Dict:
        """
        Tìm kiếm video từ API
        
        Args:
            page_index: Trang cần lấy (mặc định 1)
            page_size: Số lượng video trên mỗi trang (mặc định 100)
            
        Returns:
            Dict chứa dữ liệu phản hồi từ API
        """
        endpoint = f"{self.base_url}/api/channel/search-video"
        
        payload = {
            "pageIndex": page_index,
            "pageSize": page_size
        }
        
        try:
            response = requests.post(endpoint, headers=self.headers, json=payload)
            response.raise_for_status()
            
            data = response.json()
            self.cached_data = data
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Lỗi khi gọi API: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"Lỗi khi decode JSON: {e}")
            return None
    
    def get_all_videos(self) -> List[Dict]:
        """
        Lấy tất cả video từ tất cả các trang
        
        Returns:
            List chứa tất cả video
        """
        all_videos = []
        page_index = 1
        
        while True:
            data = self.search_videos(page_index=page_index, page_size=100)
            if not data or not data.get('items'):
                break
                
            all_videos.extend(data['items'])
            
            # Kiểm tra xem có trang tiếp theo không
            if page_index >= data.get('pagesCount', 0):
                break
                
            page_index += 1
            
        return all_videos
    
    def save_to_json(self, filename: str, data: Dict = None):
        """
        Lưu dữ liệu vào file JSON
        
        Args:
            filename: Tên file để lưu
            data: Dữ liệu cần lưu (nếu None thì lưu cached_data)
        """
        if data is None:
            data = self.cached_data
            
        if data is None:
            print("Không có dữ liệu để lưu. Hãy gọi search_videos() trước.")
            return
            
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"Đã lưu dữ liệu vào {filename}")
        except Exception as e:
            print(f"Lỗi khi lưu file: {e}")
    
    def load_from_json(self, filename: str) -> Dict:
        """
        Đọc dữ liệu từ file JSON
        
        Args:
            filename: Tên file cần đọc
            
        Returns:
            Dict chứa dữ liệu từ file
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.cached_data = data
                return data
        except FileNotFoundError:
            print(f"Không tìm thấy file {filename}")
            return None
        except Exception as e:
            print(f"Lỗi khi đọc file: {e}")
            return None

class VideoDataAnalyzer:
    def __init__(self, data: Dict = None):
        """
        Khởi tạo analyzer để phân tích dữ liệu video
        
        Args:
            data: Dữ liệu video cần phân tích
        """
        self.data = data
        self.videos = data.get('items', []) if data else []
    
    def search_by_title(self, keyword: str) -> List[Dict]:
        """
        Tìm kiếm video theo tiêu đề
        
        Args:
            keyword: Từ khóa cần tìm
            
        Returns:
            List các video có tiêu đề chứa từ khóa
        """
        results = []
        keyword_lower = keyword.lower()
        
        for video in self.videos:
            if keyword_lower in video.get('title', '').lower():
                results.append(video)
                
        return results
    
    def search_by_channel(self, channel_name: str) -> List[Dict]:
        """
        Tìm kiếm video theo tên kênh
        
        Args:
            channel_name: Tên kênh cần tìm
            
        Returns:
            List các video từ kênh đó
        """
        results = []
        channel_lower = channel_name.lower()
        
        for video in self.videos:
            if channel_lower in video.get('channelTitle', '').lower():
                results.append(video)
                
        return results
    
    def filter_by_views(self, min_views: int = 0, max_views: int = float('inf')) -> List[Dict]:
        """
        Lọc video theo số lượt xem
        
        Args:
            min_views: Số lượt xem tối thiểu
            max_views: Số lượt xem tối đa
            
        Returns:
            List các video trong khoảng lượt xem
        """
        results = []
        
        for video in self.videos:
            view_count = video.get('viewCount', 0)
            if min_views <= view_count <= max_views:
                results.append(video)
                
        return results
    
    def filter_by_date_range(self, start_date: str, end_date: str) -> List[Dict]:
        """
        Lọc video theo khoảng thời gian
        
        Args:
            start_date: Ngày bắt đầu (format: YYYY-MM-DD)
            end_date: Ngày kết thúc (format: YYYY-MM-DD)
            
        Returns:
            List các video trong khoảng thời gian
        """
        results = []
        
        try:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            
            for video in self.videos:
                published_str = video.get('publishedAt', '')
                if published_str:
                    # Chuyển đổi từ ISO format
                    published_dt = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
                    published_dt = published_dt.replace(tzinfo=None)  # Remove timezone for comparison
                    
                    if start_dt <= published_dt <= end_dt:
                        results.append(video)
                        
        except ValueError as e:
            print(f"Lỗi format ngày tháng: {e}")
            
        return results
    
    def get_top_videos(self, limit: int = 10, sort_by: str = 'viewCount') -> List[Dict]:
        """
        Lấy top video theo tiêu chí
        
        Args:
            limit: Số lượng video cần lấy
            sort_by: Tiêu chí sắp xếp ('viewCount', 'likeCount', 'commentCount')
            
        Returns:
            List các video top
        """
        if sort_by not in ['viewCount', 'likeCount', 'commentCount']:
            print("sort_by phải là 'viewCount', 'likeCount', hoặc 'commentCount'")
            return []
            
        sorted_videos = sorted(
            self.videos, 
            key=lambda x: x.get(sort_by, 0), 
            reverse=True
        )
        
        return sorted_videos[:limit]
    
    def get_statistics(self) -> Dict:
        """
        Tính thống kê tổng quan
        
        Returns:
            Dict chứa các thống kê
        """
        if not self.videos:
            return {}
            
        total_videos = len(self.videos)
        total_views = sum(video.get('viewCount', 0) for video in self.videos)
        total_likes = sum(video.get('likeCount', 0) for video in self.videos)
        total_comments = sum(video.get('commentCount', 0) for video in self.videos)
        
        channels = set(video.get('channelTitle', '') for video in self.videos)
        
        return {
            'total_videos': total_videos,
            'total_views': total_views,
            'total_likes': total_likes,
            'total_comments': total_comments,
            'unique_channels': len(channels),
            'avg_views_per_video': total_views / total_videos if total_videos > 0 else 0,
            'avg_likes_per_video': total_likes / total_videos if total_videos > 0 else 0,
            'avg_comments_per_video': total_comments / total_videos if total_videos > 0 else 0
        }
    
    def print_video_info(self, video: Dict):
        """
        In thông tin chi tiết của một video
        
        Args:
            video: Dict chứa thông tin video
        """
        print(f"Tiêu đề: {video.get('title', 'N/A')}")
        print(f"Kênh: {video.get('channelTitle', 'N/A')}")
        print(f"Lượt xem: {video.get('viewCount', 0):,}")
        print(f"Lượt thích: {video.get('likeCount', 0):,}")
        print(f"Bình luận: {video.get('commentCount', 0):,}")
        print(f"Thời lượng: {video.get('duration', 'N/A')}")
        print(f"Ngày đăng: {video.get('publishedAt', 'N/A')}")
        print(f"Mô tả: {video.get('description', 'N/A')[:100]}...")
        print(f"URL: https://www.youtube.com/watch?v={video.get('youtubeVideoId', '')}")
        print("-" * 50)

class InteractiveMenu:
    def __init__(self, client: VideoAPIClient):
        """
        Khởi tạo menu tương tác
        
        Args:
            client: VideoAPIClient instance
        """
        self.client = client
        self.current_data = None
        self.analyzer = None
    
    def show_main_menu(self):
        """
        Hiển thị menu chính
        """
        while True:
            print("\n" + "="*50)
            print("         VIDEO API QUERY TOOL")
            print("="*50)
            print("1. Tìm kiếm video (tương tác)")
            print("2. Tìm kiếm nhanh với từ khóa")
            print("3. Lọc video theo kênh")
            print("4. Xem thống kê tổng quan")
            print("5. Top video theo tiêu chí")
            print("6. Tìm kiếm nâng cao")
            print("7. Lưu dữ liệu vào file")
            print("8. Đọc dữ liệu từ file")
            print("0. Thoát")
            print("-"*50)
            
            choice = input("Chọn chức năng (0-8): ").strip()
            
            if choice == "1":
                self.interactive_search()
            elif choice == "2":
                self.quick_search()
            elif choice == "3":
                self.filter_by_channel()
            elif choice == "4":
                self.show_statistics()
            elif choice == "5":
                self.show_top_videos()
            elif choice == "6":
                self.advanced_search()
            elif choice == "7":
                self.save_data()
            elif choice == "8":
                self.load_data()
            elif choice == "0":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ. Vui lòng thử lại.")
    
    def interactive_search(self):
        """
        Tìm kiếm tương tác
        """
        data = self.client.interactive_search()
        if data:
            self.current_data = data
            self.analyzer = VideoDataAnalyzer(data)
    
    def quick_search(self):
        """
        Tìm kiếm nhanh với từ khóa
        """
        keyword = input("Nhập từ khóa tìm kiếm: ").strip()
        if not keyword:
            print("Từ khóa không được để trống.")
            return
        
        print(f"Đang tìm kiếm '{keyword}'...")
        data = self.client.search_videos(search_texts=[keyword], page_size=50)
        
        if data and data.get('items'):
            self.current_data = data
            self.analyzer = VideoDataAnalyzer(data)
            
            print(f"Tìm thấy {len(data['items'])} video:")
            for i, video in enumerate(data['items'][:10], 1):  # Hiển thị 10 video đầu
                print(f"{i}. {video.get('title', 'N/A')} - {video.get('channelTitle', 'N/A')}")
                print(f"   Lượt xem: {video.get('viewCount', 0):,}")
        else:
            print("Không tìm thấy video nào.")
    
    def filter_by_channel(self):
        """
        Lọc video theo kênh
        """
        channel_name = input("Nhập tên kênh: ").strip()
        if not channel_name:
            print("Tên kênh không được để trống.")
            return
        
        print(f"Đang lọc video từ kênh '{channel_name}'...")
        data = self.client.search_videos(channel_filter=channel_name, page_size=50)
        
        if data and data.get('items'):
            self.current_data = data
            self.analyzer = VideoDataAnalyzer(data)
            
            print(f"Tìm thấy {len(data['items'])} video từ kênh '{channel_name}':")
            for i, video in enumerate(data['items'][:10], 1):
                print(f"{i}. {video.get('title', 'N/A')}")
                print(f"   Lượt xem: {video.get('viewCount', 0):,}")
        else:
            print("Không tìm thấy video nào.")
    
    def show_statistics(self):
        """
        Hiển thị thống kê
        """
        if not self.analyzer:
            print("Chưa có dữ liệu. Vui lòng tìm kiếm video trước.")
            return
        
        stats = self.analyzer.get_statistics()
        print("\n--- THỐNG KÊ TỔNG QUAN ---")
        print(f"Tổng số video: {stats.get('total_videos', 0):,}")
        print(f"Tổng lượt xem: {stats.get('total_views', 0):,}")
        print(f"Tổng lượt thích: {stats.get('total_likes', 0):,}")
        print(f"Tổng bình luận: {stats.get('total_comments', 0):,}")
        print(f"Số kênh khác nhau: {stats.get('unique_channels', 0):,}")
        print(f"Trung bình lượt xem/video: {stats.get('avg_views_per_video', 0):,.0f}")
        print(f"Trung bình lượt thích/video: {stats.get('avg_likes_per_video', 0):,.0f}")
        print(f"Trung bình bình luận/video: {stats.get('avg_comments_per_video', 0):,.0f}")
    
    def show_top_videos(self):
        """
        Hiển thị top video
        """
        if not self.analyzer:
            print("Chưa có dữ liệu. Vui lòng tìm kiếm video trước.")
            return
        
        print("Chọn tiêu chí sắp xếp:")
        print("1. Lượt xem (viewCount)")
        print("2. Lượt thích (likeCount)")
        print("3. Bình luận (commentCount)")
        
        choice = input("Chọn tiêu chí (1-3): ").strip()
        sort_mapping = {"1": "viewCount", "2": "likeCount", "3": "commentCount"}
        sort_by = sort_mapping.get(choice, "viewCount")
        
        try:
            limit = int(input("Số lượng video cần hiển thị (mặc định 10): ") or "10")
        except ValueError:
            limit = 10
        
        top_videos = self.analyzer.get_top_videos(limit=limit, sort_by=sort_by)
        
        print(f"\n--- TOP {limit} VIDEO THEO {sort_by.upper()} ---")
        for i, video in enumerate(top_videos, 1):
            print(f"{i}. {video.get('title', 'N/A')}")
            print(f"   Kênh: {video.get('channelTitle', 'N/A')}")
            print(f"   {sort_by}: {video.get(sort_by, 0):,}")
            print()
    
    def advanced_search(self):
        """
        Tìm kiếm nâng cao
        """
        print("\n--- TÌM KIẾM NÂNG CAO ---")
        
        # Lấy dữ liệu hiện tại hoặc tìm kiếm mới
        if not self.current_data:
            print("Đang lấy dữ liệu...")
            data = self.client.search_videos(page_size=100)
            if data:
                self.current_data = data
                self.analyzer = VideoDataAnalyzer(data)
            else:
                print("Không thể lấy dữ liệu.")
                return
        
        while True:
            print("\nChọn loại tìm kiếm:")
            print("1. Tìm theo tiêu đề")
            print("2. Tìm theo kênh")
            print("3. Lọc theo lượt xem")
            print("4. Lọc theo ngày đăng")
            print("0. Quay lại")
            
            choice = input("Chọn (0-4): ").strip()
            
            if choice == "1":
                keyword = input("Nhập từ khóa trong tiêu đề: ").strip()
                if keyword:
                    results = self.analyzer.search_by_title(keyword)
                    self.display_search_results(results, f"tiêu đề chứa '{keyword}'")
            
            elif choice == "2":
                channel = input("Nhập tên kênh: ").strip()
                if channel:
                    results = self.analyzer.search_by_channel(channel)
                    self.display_search_results(results, f"kênh '{channel}'")
            
            elif choice == "3":
                try:
                    min_views = int(input("Lượt xem tối thiểu (0): ") or "0")
                    max_views = input("Lượt xem tối đa (Enter để bỏ qua): ").strip()
                    max_views = int(max_views) if max_views else float('inf')
                    
                    results = self.analyzer.filter_by_views(min_views, max_views)
                    self.display_search_results(results, f"lượt xem từ {min_views:,} đến {max_views:,}")
                except ValueError:
                    print("Số lượt xem không hợp lệ.")
            
            elif choice == "4":
                try:
                    start_date = input("Ngày bắt đầu (YYYY-MM-DD): ").strip()
                    end_date = input("Ngày kết thúc (YYYY-MM-DD): ").strip()
                    
                    if start_date and end_date:
                        results = self.analyzer.filter_by_date_range(start_date, end_date)
                        self.display_search_results(results, f"từ {start_date} đến {end_date}")
                    else:
                        print("Vui lòng nhập đầy đủ ngày tháng.")
                except Exception as e:
                    print(f"Lỗi: {e}")
            
            elif choice == "0":
                break
    
    def display_search_results(self, results: List[Dict], criteria: str):
        """
        Hiển thị kết quả tìm kiếm
        """
        if not results:
            print(f"Không tìm thấy video nào với tiêu chí: {criteria}")
            return
        
        print(f"\nTìm thấy {len(results)} video với tiêu chí: {criteria}")
        
        for i, video in enumerate(results[:10], 1):  # Hiển thị tối đa 10 video
            print(f"{i}. {video.get('title', 'N/A')}")
            print(f"   Kênh: {video.get('channelTitle', 'N/A')}")
            print(f"   Lượt xem: {video.get('viewCount', 0):,}")
            print(f"   Ngày đăng: {video.get('publishedAt', 'N/A')[:10]}")
        
        if len(results) > 10:
            print(f"... và {len(results) - 10} video khác")
    
    def save_data(self):
        """
        Lưu dữ liệu vào file
        """
        if not self.current_data:
            print("Chưa có dữ liệu để lưu.")
            return
        
        filename = input("Nhập tên file (mặc định 'video_data.json'): ").strip()
        if not filename:
            filename = "video_data.json"
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        self.client.save_to_json(filename, self.current_data)
    
    def load_data(self):
        """
        Đọc dữ liệu từ file
        """
        filename = input("Nhập tên file cần đọc: ").strip()
        if not filename:
            print("Tên file không được để trống.")
            return
        
        data = self.client.load_from_json(filename)
        if data:
            self.current_data = data
            self.analyzer = VideoDataAnalyzer(data)
            print(f"Đã tải {len(data.get('items', []))} video từ file {filename}")
        else:
            print("Không thể đọc file.")

def main():
    """
    Hàm main với menu tương tác
    """
    # Cấu hình API
    BASE_URL = "https://channel-api-open.hgmedia.dev"
    AUTH_TOKEN = "eyJhbGciOiJSUzI1NiIsImtpZCI6IjhDNTMxNDE4RkI1N0Q1OTdBNjVCQjg2OTcxNjQ2OThBIiwidHlwIjoiYXQrand0In0.eyJuYmYiOjE3NTc5MjMyNTUsImV4cCI6MTc1NzkyNjg1NSwiaXNzIjoiaHR0cHM6Ly9hY2NvdW50cy5oZ21lZGlhLmRldiIsImNsaWVudF9pZCI6Im1jX3N3YWdnZXJfdWkiLCJzdWIiOiIzMjg0MTlmNC0zYjZlLTRkN2ItOGNlZi04ZThhY2JlYTNhYjYiLCJhdXRoX3RpbWUiOjE3NTc1NjQ1NzcsImlkcCI6Ikdvb2dsZSIsInJvbGUiOiJBZG1pbiIsIm5hbWUiOiJhbmhuZHRAaGdtZWRpYS52biIsImVtYWlsIjoiYW5obmR0QGhnbWVkaWEudm4iLCJqdGkiOiJFOTIyNDM0NEFDOTY4NzE5NzIyQzdGOUE1MjdGMjQ0OCIsInNpZCI6Ijg3RkI2NzNCOURBNDZBNjI5REE4OUVGRDAwQjBFNzI5IiwiaWF0IjoxNzU3OTIzMjU1LCJzY29wZSI6WyJtY19hcGkiXSwiYW1yIjpbImV4dGVybmFsIl19.ON7PLn8vAW2FkFQ0uSZERwV4CcXlKVmGRSlG_59EM7oV86PVzPPGrS1rqd5u1Zmk08SXrduWx8lPfhPPXLmkLDuDWPX5ejA5JDSXVbX3v2TlS8hYNy_fKK6p1js2VR1Q0ufQda4BcCGDGdr50tgOcK4x3viLTqQ5AifQsDfKgJWC1aWNgakIV_H350xU0PN90fdH3B8bswwQvX-qAX7Nz9_HazdbWGTbwPx8XSvMV9AD528o_dVHG5sL-uQnws5JcpvVGomP0CQeTLBtFsP90cCVO9G0yzXpjxngz8aMA2Hasbw8HnjhOFMxD7bvEouNnIpxkYqwhLRNbS6CwieQbw"
    
    print("Đang khởi tạo Video API Client...")
    
    # Khởi tạo client
    client = VideoAPIClient(BASE_URL, AUTH_TOKEN)
    
    # Khởi tạo menu tương tác
    menu = InteractiveMenu(client)
    
    # Hiển thị menu chính
    menu.show_main_menu()

def demo_quick_usage():
    """
    Demo nhanh cách sử dụng API
    """
    BASE_URL = "https://channel-api-open.hgmedia.dev"
    AUTH_TOKEN = "eyJhbGciOiJSUzI1NiIsImtpZCI6IjhDNTMxNDE4RkI1N0Q1OTdBNjVCQjg2OTcxNjQ2OThBIiwidHlwIjoiYXQrand0In0.eyJuYmYiOjE3NTc5MjMyNTUsImV4cCI6MTc1NzkyNjg1NSwiaXNzIjoiaHR0cHM6Ly9hY2NvdW50cy5oZ21lZGlhLmRldiIsImNsaWVudF9pZCI6Im1jX3N3YWdnZXJfdWkiLCJzdWIiOiIzMjg0MTlmNC0zYjZlLTRkN2ItOGNlZi04ZThhY2JlYTNhYjYiLCJhdXRoX3RpbWUiOjE3NTc1NjQ1NzcsImlkcCI6Ikdvb2dsZSIsInJvbGUiOiJBZG1pbiIsIm5hbWUiOiJhbmhuZHRAaGdtZWRpYS52biIsImVtYWlsIjoiYW5obmR0QGhnbWVkaWEudm4iLCJqdGkiOiJFOTIyNDM0NEFDOTY4NzE5NzIyQzdGOUE1MjdGMjQ0OCIsInNpZCI6Ijg3RkI2NzNCOURBNDZBNjI5REE4OUVGRDAwQjBFNzI5IiwiaWF0IjoxNzU3OTIzMjU1LCJzY29wZSI6WyJtY19hcGkiXSwiYW1yIjpbImV4dGVybmFsIl19.ON7PLn8vAW2FkFQ0uSZERwV4CcXlKVmGRSlG_59EM7oV86PVzPPGrS1rqd5u1Zmk08SXrduWx8lPfhPPXLmkLDuDWPX5ejA5JDSXVbX3v2TlS8hYNy_fKK6p1js2VR1Q0ufQda4BcCGDGdr50tgOcK4x3viLTqQ5AifQsDfKgJWC1aWNgakIV_H350xU0PN90fdH3B8bswwQvX-qAX7Nz9_HazdbWGTbwPx8XSvMV9AD528o_dVHG5sL-uQnws5JcpvVGomP0CQeTLBtFsP90cCVO9G0yzXpjxngz8aMA2Hasbw8HnjhOFMxD7bvEouNnIpxkYqwhLRNbS6CwieQbw"
    
    # Khởi tạo client
    client = VideoAPIClient(BASE_URL, AUTH_TOKEN)
    
    print("=== DEMO NHANH API VIDEO CLIENT ===")
    
    # Demo 1: Tìm kiếm với từ khóa
    print("\n1. Tìm kiếm video với từ khóa 'Tranquil Music'...")
    data = client.search_videos(
        page_index=1, 
        page_size=25, 
        search_texts=["Tranquil Music"]
    )
    
    if data:
        print(f"Tìm thấy {len(data.get('items', []))} video")
        
        # Hiển thị 3 video đầu
        for i, video in enumerate(data.get('items', [])[:3], 1):
            print(f"{i}. {video.get('title', 'N/A')}")
            print(f"   Kênh: {video.get('channelTitle', 'N/A')}")
            print(f"   Lượt xem: {video.get('viewCount', 0):,}")
    
    # Demo 2: Lọc theo kênh
    print("\n2. Lọc video từ kênh 'Nature Relaxation Films'...")
    data2 = client.search_videos(
        page_index=1,
        page_size=10,
        channel_filter="Nature Relaxation Films"
    )
    
    if data2:
        print(f"Tìm thấy {len(data2.get('items', []))} video từ kênh này")
        for video in data2.get('items', []):
            print(f"- {video.get('title', 'N/A')} ({video.get('viewCount', 0):,} lượt xem)")

if __name__ == "__main__":
    # Chạy menu tương tác
    main()
    
    # Hoặc chạy demo nhanh (uncomment dòng dưới)
    # demo_quick_usage()