

## Ứng Dụng Phân Loại Cảm Xúc Tiếng Việt

Đây là ứng dụng **Desktop** (sử dụng **Tkinter**) được thiết kế để phân loại cảm xúc của văn bản tiếng Việt thành 3 nhãn: **Tích cực**, **Tiêu cực**, hoặc **Trung lập**.

### Kiến trúc và Công nghệ Nền tảng

* **Mô hình Học sâu (Core Model):** Sử dụng **PhoBERT** (biến thể BERT cho tiếng Việt) đã được tinh chỉnh (fine-tuned) để thực hiện tác vụ phân loại.
* **Tiền xử lý Ngôn ngữ:** Tích hợp quy trình tiền xử lý chuyên biệt bao gồm **tách từ** (`underthesea`) và **chuẩn hóa từ vựng** (sửa lỗi/viết tắt) để tối ưu hóa đầu vào cho mô hình.
* **Quản lý Dữ liệu:** Sử dụng **SQLite** để lưu trữ tự động và quản lý lịch sử phân loại của người dùng.
* **Thư viện Chính:** **Hugging Face Transformers** (cho PhoBERT), **PyTorch** (cho tính toán), và **Tkinter** (cho giao diện người dùng).

### ✨ Tính năng Nổi bật

1.  **Phân loại Cảm xúc 3 Lớp:** Cung cấp kết quả phân loại chi tiết cùng với **điểm tin cậy (score)**.
2.  **Giao diện Trực quan:** Ứng dụng desktop đơn giản hóa quy trình tương tác với mô hình học sâu.
3.  **Lưu trữ Lịch sử:** Ghi lại và cho phép truy vấn lịch sử phân tích, hỗ trợ nghiên cứu và theo dõi.
4.  **Khả năng Cấu hình:** Cho phép tùy chỉnh đường dẫn mô hình, tên cơ sở dữ liệu và giới hạn lịch sử thông qua file `config.ini`.

**Mục tiêu của dự án** là xây dựng một hệ thống hoàn chỉnh, tích hợp liền mạch giữa mô hình Transformer mạnh mẽ, tiền xử lý ngôn ngữ tối ưu, và giao diện người dùng thân thiện.
