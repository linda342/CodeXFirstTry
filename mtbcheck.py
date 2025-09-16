import requests
import json
from datetime import datetime
from typing import Dict, List, Optional
import os

class EditingSystemAPI:
    """
    Class để xử lý việc lấy dữ liệu từ Editing System API
    """
    
    def __init__(self):
        self.base_url = "https://bientap.hg.media/api/v1/editing/system/detail"
        self.headers = {
            'Content-Type': 'application/json'
        }
    
    def get_editing_detail(self, filename: str, user_id: str = "") -> Optional[Dict]:
        """
        Lấy chi tiết editing từ API
        
        Args:
            filename (str): Tên file cần lấy thông tin
            user_id (str): ID người dùng (mặc định rỗng)
            
        Returns:
            Dict hoặc None nếu có lỗi
        """
        try:
            payload = {
                "fileName": filename,
                "userId": user_id
            }
            
            response = requests.post(
                self.base_url, 
                headers=self.headers, 
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()  # Raise exception nếu status code không thành công
            
            return response.json()
            
        except requests.RequestException as e:
            print(f"Lỗi khi gọi API: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"Lỗi khi parse JSON: {e}")
            return None
    
    def format_editing_data(self, raw_data: Dict) -> Dict:
        """
        Format và chuẩn hóa dữ liệu từ API
        
        Args:
            raw_data (Dict): Dữ liệu thô từ API
            
        Returns:
            Dict: Dữ liệu đã được format
        """
        if not raw_data:
            return {}
        
        # Chuyển đổi thời gian từ milliseconds sang seconds
        duration_seconds = raw_data.get('duration', 0) / 1000 if raw_data.get('duration') else 0
        
        # Phân loại resources theo type
        resources_by_type = {
            'audio': [],
            'video': [],
            'image': [],
            'generated': []
        }
        
        for resource in raw_data.get('resourceEditingDtos', []):
            resource_info = {
                'title': resource.get('title', ''),
                'startTime': resource.get('startTime', 0) / 1000,  # Convert to seconds
                'endTime': resource.get('endTime', 0) / 1000,
                'inPointTime': resource.get('inPointTime', 0) / 1000,
                'outPointTime': resource.get('outPointTime', 0) / 1000,
                'resourceFileId': resource.get('resourceFileId'),
                'isProvenOrigin': resource.get('isProvenOrigin', False),
                'originType': resource.get('originType', 0)
            }
            
            # Phân loại theo resourceType
            resource_type = resource.get('resourceType', 0)
            if resource_type == 0:  # Audio
                resources_by_type['audio'].append(resource_info)
            elif resource_type == 1:  # Image
                resources_by_type['image'].append(resource_info)
            elif resource_type == 2:  # Video
                if resource.get('originType') == 3:  # Generated content
                    resources_by_type['generated'].append(resource_info)
                else:
                    resources_by_type['video'].append(resource_info)
        
        # Tạo summary statistics
        stats = {
            'total_resources': len(raw_data.get('resourceEditingDtos', [])),
            'audio_count': len(resources_by_type['audio']),
            'video_count': len(resources_by_type['video']),
            'image_count': len(resources_by_type['image']),
            'generated_count': len(resources_by_type['generated'])
        }
        
        formatted_data = {
            'metadata': {
                'filename': raw_data.get('editingFileId', ''),
                'title': raw_data.get('title', ''),
                'description': raw_data.get('description'),
                'duration_seconds': duration_seconds,
                'duration_formatted': self._format_duration(duration_seconds),
                'editing_software': raw_data.get('editingSoftware', 0),
                'resource_type': raw_data.get('resourceType', 0),
                'extracted_at': datetime.now().isoformat()
            },
            'statistics': stats,
            'resources': resources_by_type,
            'raw_data': raw_data  # Keep original data for reference
        }
        
        return formatted_data
    
    def _format_duration(self, seconds: float) -> str:
        """
        Chuyển đổi thời gian từ seconds thành format dễ đọc
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    def save_to_json(self, data: Dict, filename: str, output_dir: str = "output") -> bool:
        """
        Lưu dữ liệu vào file JSON
        
        Args:
            data (Dict): Dữ liệu cần lưu
            filename (str): Tên file output
            output_dir (str): Thư mục output
            
        Returns:
            bool: True nếu thành công
        """
        try:
            # Tạo thư mục output nếu chưa tồn tại
            os.makedirs(output_dir, exist_ok=True)
            
            filepath = os.path.join(output_dir, f"{filename}.json")
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"Đã lưu dữ liệu vào: {filepath}")
            return True
            
        except Exception as e:
            print(f"Lỗi khi lưu file: {e}")
            return False
    
    def process_filename(self, filename: str, user_id: str = "", save_file: bool = True) -> Dict:
        """
        Xử lý toàn bộ quá trình: lấy dữ liệu, format và lưu file
        
        Args:
            filename (str): Tên file cần xử lý
            user_id (str): ID người dùng
            save_file (bool): Có lưu file hay không
            
        Returns:
            Dict: Dữ liệu đã được format
        """
        print(f"Đang xử lý filename: {filename}")
        
        # 1. Lấy dữ liệu từ API
        raw_data = self.get_editing_detail(filename, user_id)
        
        if not raw_data:
            print("Không thể lấy dữ liệu từ API")
            return {}
        
        # 2. Format dữ liệu
        formatted_data = self.format_editing_data(raw_data)
        
        # 3. Lưu file nếu cần
        if save_file and formatted_data:
            output_filename = f"editing_data_{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.save_to_json(formatted_data, output_filename)
        
        # 4. In thông tin tóm tắt
        if formatted_data and 'metadata' in formatted_data:
            metadata = formatted_data['metadata']
            stats = formatted_data['statistics']
            
            print(f"\n=== THÔNG TIN DỰ ÁN ===")
            print(f"Tiêu đề: {metadata['title']}")
            print(f"Thời lượng: {metadata['duration_formatted']}")
            print(f"Tổng resources: {stats['total_resources']}")
            print(f"  - Audio: {stats['audio_count']}")
            print(f"  - Video: {stats['video_count']}")
            print(f"  - Hình ảnh: {stats['image_count']}")
            print(f"  - Generated: {stats['generated_count']}")
        
        return formatted_data


# Hàm tiện ích để sử dụng
def extract_editing_data(filename: str, user_id: str = "", save_file: bool = True) -> Dict:
    """
    Hàm tiện ích để lấy dữ liệu editing
    
    Args:
        filename (str): Tên file cần lấy thông tin
        user_id (str): ID người dùng (tùy chọn)
        save_file (bool): Có lưu file JSON hay không
        
    Returns:
        Dict: Dữ liệu đã được format
    """
    api = EditingSystemAPI()
    return api.process_filename(filename, user_id, save_file)


# Ví dụ sử dụng
if __name__ == "__main__":
    # Ví dụ 1: Sử dụng với filename có sẵn
    filename_example = "HGED5D2F282316D54A3890B859B98E725C68"
    
    print("=== VÍ DỤ SỬ DỤNG ===")
    result = extract_editing_data(filename_example)
    
    # Ví dụ 2: Nhập filename từ người dùng
    print("\n=== NHẬP FILENAME TỪ NGƯỜI DÙNG ===")
    user_filename = input("Nhập filename (hoặc Enter để bỏ qua): ").strip()
    
    if user_filename:
        user_result = extract_editing_data(user_filename)
    
    # Ví dụ 3: Xử lý nhiều filename
    filenames_to_process = [
        "HGED5D2F282316D54A3890B859B98E725C68",
        # Thêm các filename khác ở đây
    ]
    
    print("\n=== XỬ LÝ NHIỀU FILENAME ===")
    for fn in filenames_to_process:
        print(f"\nXử lý: {fn}")
        extract_editing_data(fn, save_file=True)