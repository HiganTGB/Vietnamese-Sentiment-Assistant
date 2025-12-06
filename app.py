# Import necessary libraries
import os
import torch
from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sqlite3
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from underthesea import word_tokenize
import configparser
# Setting
os.environ["KMP_DUPLICATE_LIB_OK"]="TRUE" # Fix for KMP library conflict in some environments

# --- KHỞI TẠO BIẾN CẤU HÌNH (SẼ ĐƯỢC TẢI SAU) ---
DB_NAME = 'sentiments_db.sqlite'
HISTORY_LIMIT = 50
MODEL_PATH = "model_train"
MODEL_NAME = "vinai/phobert-base-v2"
CORRECTION_DICT_FILE = 'correction_dict.txt'
CORRECTION_DICT = {}

def load_app_config(config_file='config.ini'):
    """Tải cấu hình ứng dụng từ file INI."""
    global DB_NAME, HISTORY_LIMIT, MODEL_PATH, MODEL_NAME, CORRECTION_DICT_FILE

    config = configparser.ConfigParser()
    try:
        config.read(config_file)

        # Lấy cấu hình Database
        DB_NAME = config.get('DATABASE', 'DB_NAME', fallback=DB_NAME)
        HISTORY_LIMIT = config.getint('DATABASE', 'HISTORY_LIMIT', fallback=HISTORY_LIMIT)

        # Lấy cấu hình Model
        MODEL_PATH = config.get('MODEL', 'MODEL_PATH', fallback=MODEL_PATH)
        MODEL_NAME = config.get('MODEL', 'MODEL_NAME', fallback=MODEL_NAME)

        # Lấy cấu hình Chung
        CORRECTION_DICT_FILE = config.get('GENERAL', 'CORRECTION_DICT_FILE', fallback=CORRECTION_DICT_FILE)

        print(f"Configuration loaded from {config_file}.")

    except Exception as e:
        print(f"ERROR: Could not load configuration file {config_file}. Using default values. Error: {e}")

# Gọi hàm tải cấu hình trước tiên
load_app_config()
# Label mapping:
# 0 -> NEGATIVE
# 1 -> NEUTRAL
# 2 -> POSITIVE
LABEL_MAP = {
    "LABEL_0": "NEGATIVE",
    "LABEL_1": "NEUTRAL",
    "LABEL_2": "POSITIVE"
}
VIETNAMESE_LABEL_MAP = {
    "POSITIVE": "Tích cực",
    "NEGATIVE": "Tiêu cực",
    "NEUTRAL": "Trung tính"
}
# Setting
os.environ["KMP_DUPLICATE_LIB_OK"]="TRUE" # Fix for KMP library conflict in some environments

def load_correction_dict():
    """Tải từ điển sửa lỗi từ file txt."""
    global CORRECTION_DICT
    print(f"--- Loading correction dictionary from: {CORRECTION_DICT_FILE} ---")

    loaded_dict = {}
    try:
        # Sử dụng CORRECTION_DICT_FILE đã được tải từ config.ini
        with open(CORRECTION_DICT_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and ':' in line: # Dùng dấu : như trong code cũ
                    parts = line.split(':', 1)
                    key = parts[0].strip().lower()
                    value = parts[1].strip()
                    if key and value:
                        loaded_dict[key] = value

        CORRECTION_DICT = loaded_dict
        print(f"Correction dictionary loaded successfully with {len(CORRECTION_DICT)} entries.")

    except FileNotFoundError:
        print(f"ERROR: Correction dictionary file '{CORRECTION_DICT_FILE}' not found.")
        messagebox.showerror("Lỗi Khởi tạo", f"Không tìm thấy file từ điển: {CORRECTION_DICT_FILE}")
    except Exception as e:
        print(f"ERROR loading dictionary: {e}")
        messagebox.showerror("Lỗi Khởi tạo", f"Lỗi khi đọc file từ điển: {e}")

# Gọi hàm tải từ điển sau khi tải config
load_correction_dict()


def normalize_single_token(token):
    """
    Chuẩn hóa một token:
    1. Chuyển sang chữ thường.
    2. Tra từ điển CORRECTION_DICT global để sửa lỗi/viết tắt.
    """
    token_lower = token.lower().strip()
    normalized_token = CORRECTION_DICT.get(token_lower, token_lower)
    return normalized_token
# Global pipeline instance (cached)
sentiment_pipeline = None

def load_sentiment_pipeline():
    """Loads the fine-tuned PhoBERT model and initializes the Hugging Face pipeline."""
    global sentiment_pipeline
    print(f"--- Loading model from: {MODEL_PATH} ---")
    try:
        # Load the saved tokenizer and model
        tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
        model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)

        # Construct sentiment analysis pipeline
        sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model=model,
            tokenizer=tokenizer,
            device=0 if torch.cuda.is_available() else -1  # Use GPU if available
        )
        print("Pipeline model successfully loaded.")
        return sentiment_pipeline

    except Exception as e:
        print(f"Model loading error: {e}")
        print(f"Please check if the directory '{MODEL_PATH}' exists.")
        messagebox.showerror("Initialization Error", f"Cannot load model from {MODEL_PATH}. Check path and files.")
        return None



def create_db():

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute('''
              CREATE TABLE IF NOT EXISTS sentiments
              (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  text TEXT,
                  sentiment TEXT,
                  score REAL,
                  timestamp TEXT
              )
              ''')
    conn.commit()
    conn.close()
    print(f"SQLite database created (or checked): {DB_NAME}.")


def insert_history(text_original, sentiment_label, confidence_score):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    timestamp = datetime.now().isoformat()


    c.execute("INSERT INTO sentiments (text, sentiment, score, timestamp) VALUES (?, ?, ?, ?)",
              (text_original, sentiment_label, confidence_score, timestamp))

    conn.commit()
    conn.close()
    print(f"History saved: '{text_original}' -> {sentiment_label}")


def get_history(offset=0, limit=HISTORY_LIMIT):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("SELECT * FROM sentiments ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))
    history = c.fetchall()
    conn.close()
    return history
class SentimentApp:
    def __init__(self, master, sentiment_pipeline):
        self.master = master
        master.title("Ứng dụng Phân loại Cảm xúc (Pipeline/PhoBERT 3 Lớp)")
        master.geometry("1400x600")
        master.minsize(800, 500)

        # Gán Pipeline
        self.sentiment_pipeline = sentiment_pipeline
        # Executor để chạy pipeline trong thread riêng
        self.executor = ThreadPoolExecutor(max_workers=1)

        # Biến trạng thái lịch sử
        self.history_offset = 0
        self.is_loading_history = False

        # Tạo DB
        create_db()

        # --- Thiết lập Giao diện BỐ CỤC 2 CỘT (Tiếng Việt) ---

        # Khung chứa toàn bộ ứng dụng
        main_container = ttk.Frame(master, padding="15")  # Tăng padding tổng thể
        main_container.pack(fill='both', expand=True)

        # Khung bên trái: Input & Output
        left_frame = ttk.Frame(main_container)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 15))  # Tăng khoảng cách

        # Khung bên phải: Lịch sử
        right_frame = ttk.Frame(main_container, width=400)
        right_frame.pack(side='right', fill='y')

        # ==========================================================
        # 1. KHUNG INPUT (LEFT FRAME)
        # ==========================================================

        # Tiêu đề Input
        ttk.Label(left_frame, text="NHẬP VĂN BẢN (INPUT)", font=('Arial', 14, 'bold'), foreground='#333333').pack(
            anchor='w', pady=(0, 5))

        input_frame = ttk.Frame(left_frame, relief='groove', borderwidth=1, padding="10")  # Thêm khung viền
        input_frame.pack(fill='x')

        ttk.Label(input_frame, text="Nhập cảm xúc của bạn hôm nay đê:", font=('Arial', 10)).pack(anchor='w')

        # Khung chứa ô nhập và nút (giống kiểu tin nhắn)
        input_controls_frame = ttk.Frame(input_frame)
        input_controls_frame.pack(fill='x', pady=(5, 0))

        # Ô nhập liệu
        self.input_text = scrolledtext.ScrolledText(input_controls_frame, height=5, wrap=tk.WORD, font=('Arial', 12),
                                                    relief='flat')  # Làm phẳng ô text
        self.input_text.pack(side='left', fill='x', expand=True, padx=(0, 10))

        # Nút Phân loại (Áp dụng Style 'Analyze.TButton')
        self.analyze_button = ttk.Button(input_controls_frame, text="➡️ Phân loại cảm xúc", command=self.start_analysis_thread,
                                         style='Analyze.TButton')
        self.analyze_button.pack(side='right', fill='y')

        self.status_label = ttk.Label(left_frame, text="", foreground='blue', font=('Arial', 10, 'italic'))
        self.status_label.pack(anchor='w', pady=(5, 10))

        ttk.Separator(left_frame, orient='horizontal').pack(fill='x', padx=0, pady=5)

        # ==========================================================
        # 2. KHUNG OUTPUT (LEFT FRAME)
        # ==========================================================

        ttk.Label(left_frame, text="KẾT QUẢ PHÂN LOẠI (OUTPUT)", font=('Arial', 14, 'bold'), foreground='#333333').pack(
            anchor='w', pady=(0, 5))

        output_frame = ttk.Frame(left_frame, relief='groove', borderwidth=1, padding="10")
        output_frame.pack(fill='both', expand=True)

        self.result_text = scrolledtext.ScrolledText(output_frame, height=8, state='disabled', wrap=tk.WORD,
                                                     font=('Courier New', 12), bg='#f0f0f0',
                                                     relief='flat')  # Nền sáng nhẹ
        self.result_text.pack(fill='both', expand=True, pady=(5, 0))

        # ==========================================================
        # 3. KHUNG LỊCH SỬ (RIGHT FRAME)
        # ==========================================================

        ttk.Label(right_frame, text=f"LỊCH SỬ PHÂN LOẠI (HISTORY)",
                  font=('Arial', 14, 'bold'), foreground='#333333').pack(anchor='w', pady=(0, 5), fill='x')

        # Khung lịch sử có viền và nền nhẹ
        history_box = ttk.Frame(right_frame, relief='solid', borderwidth=1, padding=5)
        history_box.pack(fill='both', expand=True)

        self.history_text = scrolledtext.ScrolledText(history_box, state='disabled', wrap=tk.WORD,
                                                      font=('Courier New', 10), bg='#fafafa', relief='flat')
        self.history_text.pack(fill='both', expand=True)

        self.load_more_button = ttk.Button(right_frame, text="Tải thêm", command=self.load_more_history)
        self.load_more_button.pack(pady=10, fill='x')

        # Load lịch sử ban đầu
        self.load_history_display(clear_existing=True)

    def start_analysis_thread(self):
        """
        Bắt đầu quá trình phân tích với các bước tiền xử lý:
        1. Kiểm tra đầu vào.
        2. Tách từ (word_tokenize).
        3. Chuẩn hóa TỪNG TOKEN (chữ thường + từ điển).
        4. Ghép lại (Join) thành chuỗi cuối cùng.
        """
        text_original = self.input_text.get('1.0', tk.END).strip()

        # 1. KIỂM TRA ĐẦU VÀO
        if not text_original or len(text_original) < 5:
            messagebox.showwarning("Ngắn thế",
                                   "Vui lòng nhập câu tiếng Việt (tối thiểu 5 ký tự) và thử lại nha!")
            return

        # --- BƯỚC TIỀN XỬ LÝ: TOKENIZE, NORMALIZE TỪNG TOKEN VÀ JOIN ---
        try:
            # 2. TÁCH TỪ (TOKENIZE)
            tokens = word_tokenize(text_original)
            print(tokens)

            # 3. CHUẨN HÓA TỪNG TOKEN
            # Áp dụng chuẩn hóa (chuyển chữ thường + từ điển) cho từng token
            normalized_tokens = [normalize_single_token(t) for t in tokens]

            # 4. GHÉP LẠI (JOIN)
            # Ghép các token đã chuẩn hóa lại thành chuỗi cuối cùng
            # (Loại bỏ bước text_normalize() toàn cục để tập trung vào token)
            text_processed = " ".join(normalized_tokens)

        except Exception as e:
            messagebox.showerror("Lỗi Tiền xử lý", f"Lỗi trong quá trình tách từ hoặc chuẩn hóa: {e}")
            return

        # Vô hiệu hóa nút và cập nhật trạng thái
        self.analyze_button.config(state='disabled')
        self.status_label.config(text="Đang phân tích... Vui lòng chờ.", foreground='blue')

        # Chạy hàm phân tích trong luồng phụ
        future = self.executor.submit(self.run_pipeline_analysis, text_processed)
        # Truyền cả văn bản gốc và đã xử lý vào hàm callback
        future.add_done_callback(lambda f: self.on_analysis_complete(f, text_original, text_processed))

    def run_pipeline_analysis(self, text):
        """Function executed in the background thread to call the Transformer Pipeline."""
        try:
            results = self.sentiment_pipeline(text)
            return results[0]  # Return the first result
        except Exception as e:
            return e  # Return the error if one occurs

    def on_analysis_complete(self, future, text_original, text_processed):
        """Xử lý kết quả sau khi luồng phụ hoàn thành và áp dụng tô màu cho Nhãn."""
        self.analyze_button.config(state='normal')
        self.status_label.config(text="", foreground='black')

        result = future.result()

        if isinstance(result, Exception):
            messagebox.showerror("Lỗi Phân loại", "Câu không hợp lệ hoặc lỗi pipeline. Vui lòng thử lại!")
            return

        # 1. Process Result
        label_key = result['label']
        score = result['score']
        sentiment_label_eng = LABEL_MAP.get(label_key, label_key)
        sentiment_label_vietnamese = VIETNAMESE_LABEL_MAP.get(sentiment_label_eng)
        # 2. Định nghĩa TAG màu dựa trên nhãn
        # (Chỉ cần định nghĩa một lần, nhưng đặt ở đây để tiện thay đổi)
        self.result_text.tag_configure('positive_tag', foreground='#008000', font=('Courier New', 12, 'bold'))
        self.result_text.tag_configure('negative_tag', foreground='#FF0000', font=('Courier New', 12, 'bold'))
        self.result_text.tag_configure('neutral_tag', foreground='#0000FF', font=('Courier New', 12, 'bold'))

        # Chọn tag tương ứng
        if sentiment_label_eng == "POSITIVE":
            label_tag = 'positive_tag'
        elif sentiment_label_eng == "NEGATIVE":
            label_tag = 'negative_tag'
        else:
            label_tag = 'neutral_tag'

        # 3. Format Dictionary Output
        result_dict = {
            "text": text_processed,
            "sentiment": sentiment_label_eng
        }

        # 4. Hiển thị kết quả (Sử dụng TAG)
        self.result_text.config(state='normal')
        self.result_text.delete('1.0', tk.END)

       # self.result_text.insert(tk.END, f"CÂU GỐC: {text_original}\n")
       # self.result_text.insert(tk.END, f"CÂU ĐÃ XỬ LÝ: {text_processed}\n")
      #  self.result_text.insert(tk.END, f"\n{'-' * 30}\n")
        self.result_text.insert(tk.END, f"KẾT QUẢ PHÂN LOẠI:\n")

        # Chèn nhãn và áp dụng TAG màu
        label_text = f"Nhãn: {sentiment_label_vietnamese}"
        self.result_text.insert(tk.END, label_text, label_tag)
        self.result_text.insert(tk.END, f" ({label_key})\n")

        self.result_text.insert(tk.END, f"Điểm tin cậy: {score:.4f}\n")
      #  self.result_text.insert(tk.END, f"Đầu ra Dictionary: {result_dict}\n")
        self.result_text.config(state='disabled')
        self.input_text.delete('1.0', tk.END)
        # 5. Lưu lịch sử và cập nhật hiển thị (cần load lại lịch sử để thấy màu mới)
        insert_history(text_original, sentiment_label_eng, score)
        self.load_history_display(clear_existing=True)

    def load_history_display(self, clear_existing=False):
        """Tải và hiển thị lịch sử từ SQLite với giới hạn và tính năng tải thêm, có tô màu."""

        # 1. Xử lý khởi tạo/xóa lịch sử cũ
        if clear_existing:
            self.history_offset = 0
            self.history_text.config(state='normal')
            self.history_text.delete('1.0', tk.END)
            self.history_text.config(state='disabled')

        # 2. Định nghĩa TAG màu trong History Box (để đảm bảo có thể sử dụng)
        self.history_text.tag_configure('h_positive_tag', foreground='#008000', font=('Courier New', 10, 'bold'))
        self.history_text.tag_configure('h_negative_tag', foreground='#FF0000', font=('Courier New', 10, 'bold'))
        self.history_text.tag_configure('h_neutral_tag', foreground='#0000FF', font=('Courier New', 10, 'bold'))

        # 3. Tải dữ liệu
        history = get_history(offset=self.history_offset, limit=HISTORY_LIMIT)

        self.history_text.config(state='normal')

        # 4. Kiểm tra và hiển thị
        if not history and self.history_offset == 0:
            self.history_text.insert(tk.END, "Chưa có lịch sử phân loại nào.\n")
            self.load_more_button.config(state='disabled')
        elif not history:
            self.history_text.insert(tk.END, "\n--- ĐÃ TẢI HẾT LỊCH SỬ --- \n")
            self.load_more_button.config(state='disabled')
        else:
            if self.history_offset > 0:
                self.history_text.insert(tk.END, "\n--- TẢI THÊM BẢN GHI --- \n")

            # Định dạng và chèn từng bản ghi
            for item in history:
                _id, original, label, score, timestamp = item

                # Chọn tag tương ứng cho Lịch sử
                if label == "POSITIVE":
                    label_tag_h = 'h_positive_tag'
                elif label == "NEGATIVE":
                    label_tag_h = 'h_negative_tag'
                else:
                    label_tag_h = 'h_neutral_tag'

                # Chèn các phần văn bản
                self.history_text.insert(tk.END, f"[{timestamp}] ID:{_id}\n")
                self.history_text.insert(tk.END, f"  - text: '{original}'\n")
                self.history_text.insert(tk.END, f"  - sentiment:  ")

                # Chèn nhãn cảm xúc với TAG màu
                self.history_text.insert(tk.END, label, label_tag_h)

                self.history_text.insert(tk.END, f" (Score: {score:.4f})\n")
                self.history_text.insert(tk.END, "------\n")

            # Cập nhật OFFSET cho lần tải tiếp theo
            self.history_offset += len(history)
            self.load_more_button.config(state='normal')

        self.history_text.config(state='disabled')
        self.history_text.see(tk.END)  # Cuộn xuống cuối

    def load_more_history(self):
        """Tải thêm lịch sử (HISTORY_LIMIT bản ghi) khi nút được nhấn."""
        self.load_history_display(clear_existing=False)


if __name__ == "__main__":
    # --- Initialization ---

    # 1. Load Pipeline
    sentiment_pipeline_instance = load_sentiment_pipeline()

    if sentiment_pipeline_instance:
        # 2. Initialize and run GUI
        root = tk.Tk()
        style = ttk.Style(root)  # <--- Thêm dòng này
        # Chọn chủ đề hiện đại (clam, alt, ...)
        style.theme_use('clam')  # <--- Thêm dòng này

        # Tùy chỉnh màu sắc chính cho theme clam (làm cho giao diện nổi bật hơn)
        style.configure('TButton', font=('Arial', 10), padding=6)
        style.map('TButton', background=[('active', 'lightblue')])

        # Tạo kiểu đặc biệt cho nút Phân loại (nút chính)
        style.configure('Analyze.TButton', background='#4CAF50', foreground='white', font=('Arial', 12, 'bold'))
        style.map('Analyze.TButton', background=[('active', '#45a049')])

        app = SentimentApp(root, sentiment_pipeline_instance)
        root.mainloop()
    else:
        print("Application startup failed due to model loading error.")