import os
import torch
import clip
import chromadb
import numpy as np
import math
from PIL import Image
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from tqdm import tqdm

# --- 1. 初始化設定 ---
# 圖片實際存放的路徑
IMAGE_DIR = r"D:\穿搭clip\CLIP\for_CLIP_clothing\for_CLIP_clothing\IMAGES"

device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

# 初始化 ChromaDB (資料會存在專案目錄下的 my_outfit_db 資料夾)
client = chromadb.PersistentClient(path="./my_outfit_db")
collection = client.get_or_create_collection(name="outfits")

app = FastAPI()

# --- 2. 跨來源資源共享 (CORS) ---
# 允許 React (localhost:3000) 存取這個 API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 3. 靜態檔案服務 ---
# 讓前端可以透過 http://localhost:8000/static/filename.jpg 讀取圖片
if os.path.exists(IMAGE_DIR):
    app.mount("/static", StaticFiles(directory=IMAGE_DIR), name="static")
else:
    print(f"警告：找不到圖片路徑 {IMAGE_DIR}")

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
async def search(query: str, n_results: int = 5):
    """根據文字搜尋最接近的穿搭照片"""
    query_vector = get_text_embedding(query)
    results = collection.query(
        query_embeddings=[query_vector.tolist()], 
        n_results=n_results
    )
    
    # 這裡回傳檔名，前端再自己拼接 /static/ 前綴
    # results['documents'][0] 存的是原本的完整路徑
    filenames = [os.path.basename(doc) for doc in results['documents'][0]]
    
    return {
        "query": query,
        "results": filenames
    }

@app.post("/init_db")
async def initialize_database():
    """自動掃描資料夾並將所有圖片建立索引 (僅需執行一次)"""
    image_files = [os.path.join(IMAGE_DIR, f) for f in os.listdir(IMAGE_DIR) 
                   if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    count = 0
    for path in tqdm(image_files, desc="Encoding images"):
        try:
            # 檢查是否已經存在，避免重複加入
            existing = collection.get(ids=[os.path.basename(path)])
            if len(existing['ids']) > 0:
                continue
                
            embedding = get_single_image_embedding(path)
            collection.add(
                embeddings=[embedding.tolist()],
                documents=[path], # 存完整路徑以便以後參考
                ids=[os.path.basename(path)] # 用檔名當唯一 ID
            )
            count += 1
        except Exception as e:
            print(f"處理 {path} 失敗: {e}")
            
    return {"status": "success", "message": f"Added {count} new images to database"}

@app.get("/")
def read_root():
    return {"message": "穿搭搜尋後端已啟動"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)