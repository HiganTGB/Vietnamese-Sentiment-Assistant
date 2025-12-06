import pandas as pd
import numpy as np
import torch
from datasets import Dataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer
)

# Tên mô hình PhoBERT-base-v2
MODEL_NAME = "vinai/phobert-base-v2"

# CHỈNH SỬA: PHÂN LOẠI 3 NHÃN
# 0: NEGATIVE (Tiêu cực)
# 1: NEUTRAL (Trung lập)
# 2: POSITIVE (Tích cực)
NUM_LABELS = 3

# Tên file CSV thực tế của bạn
file_name = [
    "lucky_data.csv", "love_data.csv", "ecommerce_data.csv",
    "sport_data.csv", "subject_data.csv", "money_data.csv",
    "attitude_data.csv", "review_data.csv", "weather_data.csv",
    "coding_data.csv"
]
# Ký tự phân tách
CSV_DELIMITER = "|"

# --- 1. Đọc và Tiền xử lý Dữ liệu Thực tế ---
print(f"--- Đọc và tổng hợp dữ liệu từ {len(file_name)} files ---")


def load_all_data(file_list, delimiter):
    """Đọc tất cả các file CSV và gộp chúng lại."""
    all_dfs = []
    for file in file_list:
        try:
            df_temp = pd.read_csv(
                file,
                sep=delimiter,
                header=None,
                names=['text', 'rating'],
                encoding='utf-8'
            )
            all_dfs.append(df_temp)
            print(f"   -> Đã tải {file} ({len(df_temp)} dòng)")
        except FileNotFoundError:
            print(f"   -> ⚠️ Bỏ qua: Không tìm thấy file {file}. Vui lòng kiểm tra lại đường dẫn.")
        except Exception as e:
            print(f"   -> ❌ Lỗi khi đọc file {file}: {e}")

    if not all_dfs:
        raise ValueError("Không có file dữ liệu nào được tải thành công.")

    return pd.concat(all_dfs, ignore_index=True)


try:
    df = load_all_data(file_name, CSV_DELIMITER)
    df.dropna(inplace=True)
    print(f"✅ Tổng số dòng dữ liệu hợp lệ: {len(df)}")
except ValueError as e:
    print(f"❌ Dừng chương trình: {e}")
    exit()


# Ánh xạ Rating 1-5 sang Nhãn 0-2 (3 lớp)
def map_rating_to_label(rating):
    # Đảm bảo rating là số nguyên
    try:
        rating = int(rating)
    except ValueError:
        return np.nan  # Loại bỏ dòng không phải số

    if rating <= 2:
        return 0  # NEGATIVE (1, 2)
    elif rating == 3:
        return 1  # NEUTRAL (3)
    else:
        return 2  # POSITIVE (4, 5)


df['label'] = df['rating'].apply(map_rating_to_label)
df.dropna(subset=['label'], inplace=True)  # Loại bỏ dòng không thể ánh xạ
df['label'] = df['label'].astype(int)  # Chuyển nhãn về kiểu số nguyên

# Kiểm tra phân bổ nhãn (Optional)
print("\n--- Phân bổ Nhãn ---")
print(df['label'].value_counts())

# Chia dữ liệu (80% train, 20% eval)
train_df, eval_df = train_test_split(df, test_size=0.20, random_state=42, stratify=df['label'])
train_dataset = Dataset.from_pandas(train_df[['text', 'label']])
eval_dataset = Dataset.from_pandas(eval_df[['text', 'label']])

# Tải Tokenizer
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, use_fast=False)


# Hàm tiền xử lý (Tokenization)
def preprocess_function(examples):
    return tokenizer(examples['text'], truncation=True, padding='max_length', max_length=128)


# Áp dụng hàm tiền xử lý
tokenized_train_dataset = train_dataset.map(preprocess_function, batched=True)
tokenized_eval_dataset = eval_dataset.map(preprocess_function, batched=True)

# Chuẩn bị cột cho Trainer
tokenized_train_dataset = tokenized_train_dataset.remove_columns(["text"])
tokenized_eval_dataset = tokenized_eval_dataset.remove_columns(["text"])
# Bỏ cột __index_level_0__ nếu có
if "__index_level_0__" in tokenized_train_dataset.column_names:
    tokenized_train_dataset = tokenized_train_dataset.remove_columns(["__index_level_0__"])
if "__index_level_0__" in tokenized_eval_dataset.column_names:
    tokenized_eval_dataset = tokenized_eval_dataset.remove_columns(["__index_level_0__"])

tokenized_train_dataset.set_format("torch")
tokenized_eval_dataset.set_format("torch")

print("✅ Hoàn thành tiền xử lý dữ liệu.")

# --- 2. Tải Mô hình và Thiết lập Trainer ---
print(f"--- Tải mô hình {MODEL_NAME} với {NUM_LABELS} nhãn ---")
# Tải mô hình và tự động thêm đầu phân loại
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=NUM_LABELS)


# Hàm tính toán số liệu cho 3 lớp
def compute_metrics(eval_pred):
    logits, labels = eval_pred
    predictions = np.argmax(logits, axis=-1)
    acc = accuracy_score(labels, predictions)

    # Tính Precision, Recall, F1-score cho từng lớp và weighted average
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, predictions, average='weighted', zero_division=0
    )

    return {
        'accuracy': acc,
        'f1_score_weighted': f1,
        'precision_weighted': precision,
        'recall_weighted': recall
    }


# Định nghĩa các đối số huấn luyện
training_args = TrainingArguments(
    output_dir='./phobert_finetune_results',
    num_train_epochs=3,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    warmup_steps=100,
    weight_decay=0.01,
    logging_dir='./phobert_finetune_logs',
    logging_steps=50,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model='f1_score_weighted',
    greater_is_better=True,
)

# Khởi tạo Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_train_dataset,
    eval_dataset=tokenized_eval_dataset,
    compute_metrics=compute_metrics,
)

# --- 3. BẮT ĐẦU HUẤN LUYỆN ---
print(f"\n--- BẮT ĐẦU QUÁ TRÌNH TINH CHỈNH ({len(train_dataset)} mẫu train) ---")
# Dòng này sẽ bắt đầu quá trình huấn luyện mô hình
trainer.train()

# --- 4. Lưu Mô hình ---
final_model_path = "../model_train"
trainer.save_model(final_model_path)
tokenizer.save_pretrained(final_model_path)

print(f"\n✅ Mô hình đã được tinh chỉnh và lưu tại: {final_model_path} (Cần chạy trainer.train() để tạo file)")