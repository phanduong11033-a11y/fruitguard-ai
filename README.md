# 🍎 FruitGuard AI

## Giới thiệu đề tài

Xây dựng hệ thống AI nhận diện và đánh giá chất lượng
trái cây từ hình ảnh.

FruitGuard AI ứng dụng trí tuệ nhân tạo, thị giác máy
tính và mô hình YOLOv8 để nhận diện trái cây và đánh
giá chất lượng ngoại quan thông qua hình ảnh.

## Thông tin sinh viên

- Sinh viên: Phan Thị Ánh Dương
- MSSV: 2151220157
- Lớp: 22CT1
- GVHD: Trương Ngọc Châu
- Trường Đại học Kiến trúc Đà Nẵng
- Đồ án tốt nghiệp năm 2026

## Chức năng chính

- Tải lên và xem trước hình ảnh.
- Nhận diện táo, chuối và cam.
- Phân loại chất lượng Fresh và Rotten.
- Hiển thị Bounding Box.
- Hiển thị độ tin cậy của mô hình.
- Đưa ra khuyến nghị sử dụng.
- Lưu trữ lịch sử phân tích.
- Tìm kiếm theo bộ lọc trái cây và chất lượng.
- Xem chi tiết và xóa lịch sử.
- Thống kê kết quả phân tích.
- Kiểm tra trạng thái hệ thống.

## Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Frontend | ReactJS, Vite |
| Backend | Python, FastAPI |
| AI | YOLOv8, Ultralytics, PyTorch |
| Database | PostgreSQL |
| Web Server | Nginx |
| Deployment | Docker Compose |
| Training | Google Colab, NVIDIA T4 |
| Annotation | LabelImg |

## Kiến trúc hệ thống

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[YOLOv8 Custom Detection]
    D --> E[Crop Fruit Image]
    E --> F[YOLOv8 Classification V2]
    F --> C
    C <--> G[(PostgreSQL)]
    C --> B
```

## Mô hình AI

| Model | Chức năng |
|---|---|
| best.pt | Classification V1 |
| best_v2.pt | Classification V2 |
| best_detection.pt | Custom Detection |

Các trọng số được lưu tại backend/models/.

## Kết quả thực nghiệm

### Classification

| Chỉ số | V1 | V2 |
|---|---:|---:|
| Accuracy | 82.17% | 100% |
| Macro Precision | 87.05% | 100% |
| Macro Recall | 79.52% | 100% |
| Macro F1-score | 80.38% | 100% |

Tập kiểm thử gồm 2.698 hình ảnh.

### Object Detection

| Chỉ số | Pretrained | Custom |
|---|---:|---:|
| Precision | 73.55% | 80.63% |
| Recall | 43.33% | 75.94% |
| mAP50 | 64.25% | 80.38% |
| mAP50-95 | 38.30% | 56.45% |

Tập kiểm thử Detection gồm 30 hình ảnh.

Các kết quả trên chỉ phản ánh hiệu năng trên tập
kiểm thử đã sử dụng, không đảm bảo độ chính xác
tương đương trên mọi hình ảnh thực tế.

## Dataset

Fruits Fresh and Rotten for Classification:

https://www.kaggle.com/datasets/sriramr/fruits-fresh-and-rotten-for-classification

- Classification: 13.599 hình ảnh.
- Custom Detection: 665 hình ảnh.
- Loại trái cây: Apple, Banana, Orange.
- Chất lượng: Fresh, Rotten.

Các bộ dữ liệu huấn luyện dung lượng lớn không
được đưa trực tiếp lên repository.

## Cấu trúc dự án

```text
fruitguard-ai/
├── backend/
│   ├── models/
│   ├── main.py
│   ├── database.py
│   ├── init_db.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── nginx.conf
│   └── Dockerfile
├── dataset/
├── prepare_dataset.py
├── prepare_detection_dataset.py
├── auto_label_detection.py
├── build_training_dataset.py
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Cài đặt và chạy hệ thống

### Yêu cầu

- Git
- Docker Desktop
- Docker Compose

### Clone repository

```bash
git clone https://github.com/phanduong11033-a11y/fruitguard-ai.git
cd fruitguard-ai
```

### Cấu hình môi trường

Sao chép .env.example thành .env.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Cấu hình mật khẩu PostgreSQL trong file .env.

### Tạo volume cơ sở dữ liệu

Đối với môi trường cài đặt mới, đặt
POSTGRES_VOLUME=fruitguard_data trong file .env.

```bash
docker volume create fruitguard_data
```

### Khởi động hệ thống

```bash
docker compose up -d --build
```

### Khởi tạo bảng dữ liệu

```bash
docker compose exec backend python init_db.py
```

### Kiểm tra container

```bash
docker compose ps
```

### Truy cập hệ thống

- Website: http://localhost:8080
- Health Check: http://localhost:8080/api/api/health

## Danh sách API Backend

| Method | Endpoint | Chức năng |
|---|---|---|
| GET | /api/health | Kiểm tra hệ thống |
| POST | /predict | Phân tích hình ảnh |
| GET | /api/history | Danh sách lịch sử |
| GET | /api/history/{id} | Chi tiết lịch sử |
| DELETE | /api/history/{id} | Xóa lịch sử |
| GET | /api/statistics | Thống kê |

## Dừng hệ thống

```bash
docker compose down
```

## Hạn chế

- Hỗ trợ ba loại trái cây.
- Phân loại hai trạng thái Fresh và Rotten.
- Ưu tiên đối tượng có độ tin cậy nhận diện cao nhất.
- Chưa đánh giá mức độ hư hỏng theo phần trăm.
- Không thay thế quy trình kiểm định an toàn thực phẩm.

## Hướng phát triển

- Mở rộng số lượng loại trái cây.
- Phân loại nhiều mức chất lượng.
- Phân vùng và đánh giá mức độ hư hỏng.
- Nhận diện thời gian thực bằng camera.
- Phát triển ứng dụng di động.

## Tác giả

Phan Thị Ánh Dương - 2151220157

Graduation Project 2026 - FruitGuard AI.