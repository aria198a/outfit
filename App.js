// 在 React 元件中 (例如 App.js)
import React, { useState } from 'react';
import axios from 'axios';

function SearchPage() {
  const [query, setQuery] = useState('');
  const [images, setImages] = useState([]);

  const handleSearch = async () => {
    try {
      // 呼叫你的 FastAPI 後端
      const response = await axios.get(`http://localhost:8000/search`, {
        params: { query: query } // 這樣寫比字串拼接更安全
      });
      
      // ChromaDB 回傳的資料結構通常在 results.documents 裡
      setImages(response.data.results[0]); 
    } catch (error) {
      console.error("搜尋出錯了：", error);
    }
  };

  return (
    <div>
      <input value={query} onChange={(e) => setQuery(e.target.value)} />
      <button onClick={handleSearch}>搜尋穿搭</button>
      <div className="image-grid">
        {images.map((path, index) => (
          <img key={index} src={`http://localhost:8000/images/${path}`} alt="outfit" />
        ))}
      </div>
    </div>
  );
}