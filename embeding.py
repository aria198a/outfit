import os
import math
import numpy as np
import torch
import matplotlib.pyplot as plt
from tqdm import tqdm
from PIL import Image
import clip

# 1. 環境設定與模型載入
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device, jit=False)

# 2. 【關鍵修正】定義圖片路徑 (沿用之前的修正)
main_dir = r"D:\outfit\data\IMAGES"
images_files = []

if os.path.exists(main_dir):
    for dir_path, dir_names, file_names in os.walk(main_dir):
        for file in file_names:
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                images_files.append(os.path.join(dir_path, file))
    print(f"找到照片數量: {len(images_files)}")
else:
    print("找不到路徑，請確認資料夾結構！")

# 3. 定義 Embedding 函數
def get_image_embedding(model, images):
    image_preproc = torch.stack([preprocess(image) for image in images]).to(device)
    with torch.no_grad():
        image_embeddings = model.encode_image(image_preproc)
        image_embeddings = image_embeddings / image_embeddings.norm(dim=-1, keepdim=True)
    return image_embeddings.cpu().numpy()

def get_text_embedding(model, text_query):
    with torch.no_grad():
        text_embedding = model.encode_text(clip.tokenize(text_query).to(device))
        text_embedding = text_embedding / text_embedding.norm(dim=-1, keepdim=True)
    return text_embedding.cpu().numpy()

# 4. 批次處理圖片
batch_size = 32
image_embeddings = []

for i in tqdm(range(math.ceil(len(images_files)/batch_size))):
    batch_files = images_files[batch_size * i : batch_size * (i+1)]
    # 加一點防護，確保圖片讀取正常
    batch_images = [Image.open(path).convert("RGB") for path in batch_files]
    batch_embeddings = get_image_embedding(model, batch_images)
    image_embeddings.append(batch_embeddings)

image_embeddings = np.concatenate(image_embeddings)

# 5. 定義搜尋與顯示函數
def find_best_matches(text_embeddings, image_embeddings, images_files, results_count):
    similarities = (image_embeddings @ text_embeddings.T).squeeze(1)
    best_match_image_idx = (-similarities).argsort()
    return [images_files[i] for i in best_match_image_idx[:results_count]], similarities[best_match_image_idx]

def text_query_image(model, text_query, image_embeddings, images_files, result_count=3):
    text_embeddings = get_text_embedding(model, text_query)
    best_image_ids, best_similarities = find_best_matches(text_embeddings, image_embeddings, images_files, result_count)

    plt.figure(figsize=(20, 10))
    for i, path in enumerate(best_image_ids):
        plt.subplot(1, len(best_image_ids), i+1)
        plt.imshow(Image.open(path))
        plt.title(f"similarity : {best_similarities[i]:.4f}")
    plt.tight_layout()
    plt.show()

# 6. 測試搜尋
# 範例：搜尋「紅色的衣服」
text_query_image(model, "Clothing suitable for men to attend weddings", image_embeddings, images_files)