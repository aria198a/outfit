import os
import torch
import clip
import chromadb
import numpy as np
from PIL import Image
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from tqdm import tqdm

app = FastAPI()

# --- 1. 初始化設定 ---
# 確保路徑指向你 D 槽解壓後的正確位置
IMAGE_DIR = r"D:\outfit\data\IMAGES\for_CLIP_clothing\IMAGES"

# 使用你的 RTX 4080 SUPER / RTX 4500 Ada 加速
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"目前使用的設備: {device}")
model, preprocess = clip.load("ViT-B/32", device=device)

# 初始化 ChromaDB (持久化儲存向量數據)
client = chromadb.PersistentClient(path="./my_outfit_db")
collection = client.get_or_create_collection(name="outfits")

# --- 2. 跨來源資源共享 (CORS) ---
# 解決前端連線失敗報錯的關鍵
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 3. 靜態檔案服務 ---
# 前端圖片顯示的來源：http://localhost:8000/static/filename.jpg
if os.path.exists(IMAGE_DIR):
    app.mount("/static", StaticFiles(directory=IMAGE_DIR), name="static")
else:
    print(f"❌ 警告：找不到圖片路徑 {IMAGE_DIR}，請檢查資料夾！")

# --- 4. 核心運算函數 ---
def get_single_image_embedding(img_path):
    image = preprocess(Image.open(img_path)).unsqueeze(0).to(device)
    with torch.no_grad():
        embedding = model.encode_image(image)
        embedding /= embedding.norm(dim=-1, keepdim=True)
    return embedding.cpu().numpy().flatten()

def get_text_embedding(text):
    text_tokens = clip.tokenize([text]).to(device)
    with torch.no_grad():
        embedding = model.encode_text(text_tokens)
        embedding /= embedding.norm(dim=-1, keepdim=True)
    return embedding.cpu().numpy().flatten()

# --- 5. API 路由 ---

@app.get("/search")
async def search(query: str, n_results: int = 6):
    """根據文字搜尋最接近的穿搭照片"""
    query_vector = get_text_embedding(query)
    results = collection.query(
        query_embeddings=[query_vector.tolist()], 
        n_results=n_results
    )
    # 提取檔名回傳給前端
    filenames = [os.path.basename(doc) for doc in results['documents'][0]]
    return {"results": filenames}

@app.post("/init_db")
async def initialize_database():
    """掃描資料夾並建立索引"""
    image_files = [os.path.join(IMAGE_DIR, f) for f in os.listdir(IMAGE_DIR) 
                   if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    count = 0
    for path in tqdm(image_files, desc="Encoding images"):
        try:
            # 以檔名作為 ID 避免重複加入
            img_id = os.path.basename(path)
            existing = collection.get(ids=[img_id])
            if len(existing['ids']) > 0:
                continue
                
            embedding = get_single_image_embedding(path)
            collection.add(
                embeddings=[embedding.tolist()],
                documents=[path],
                ids=[img_id]
            )
            count += 1
        except Exception as e:
            print(f"處理 {path} 失敗: {e}")
            
    return {"status": "success", "message": f"新增了 {count} 張圖片到資料庫"}

@app.get("/")
def read_root():
    return {"message": "穿搭搜尋後端已啟動"}

if __name__ == "__main__":
    import uvicorn
    # 使用 0.0.0.0 確保區網內也能測試
    uvicorn.run(app, host="0.0.0.0", port=8000)