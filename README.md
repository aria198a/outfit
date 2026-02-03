# 👗 AI 智慧穿搭搜尋系統 (CLIP-based Outfit Search System)

本專案是一款利用 OpenAI CLIP 模型實現的語義穿搭搜尋系統。使用者只需輸入描述性文字（如「韓系深色穿搭」、「碎花洋裝」），系統即可透過向量比對，從海量圖庫中精準檢索出最符合描述的服裝照片。

## 🌟 專案亮點
- **Zero-shot 語義搜尋**：利用 OpenAI CLIP (ViT-B/32) 模型，無需預先標記圖片即可理解複雜的時尚風格描述。
- **高效向量運算**：使用 ChromaDB 進行向量特徵持久化儲存，支援毫秒級的相似度檢索。
- **硬體加速支援**：針對 NVIDIA GPU (如 RTX 4080 SUPER / RTX 4500 Ada) 進行 CUDA 優化，大幅提升模型推論與 Embedding 速度。
- **全棧架構**：後端採用 FastAPI 提供非同步 API，前端使用 React.js 構建現代化互動式介面。

## 🛠️ 技術棧 (Tech Stack)
- **Model:** OpenAI CLIP
- **Vector Database:** ChromaDB
- **Backend:** Python, FastAPI
- **Frontend:** React.js, Axios
- **Deployment:** Windows (Supports WSL2/Ubuntu)

## 📂 目錄結構
- `backend.py`: 核心 API 邏輯與 CLIP 模型初始化。
- `embeding.py`: 離線圖片向量化工具。
- `frontend/`: React 前端原始碼。
- `my_outfit_db/`: ChromaDB 向量儲存目錄（建議忽略上傳）。
- `data/`: 存放穿搭原始圖片集。

## 🚀 快速啟動

### 1. 環境安裝
建議使用 Conda 建立虛擬環境：
```bash
conda create -n outfit_env python=3.10
conda activate outfit_env
pip install torch clip-openai chromadb fastapi uvicorn pillow tqdm