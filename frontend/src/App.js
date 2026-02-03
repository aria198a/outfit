import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!query) return;
    setLoading(true);
    try {
      // 確保連線到後端的 8000 埠
      const response = await axios.get('http://127.0.0.1:8000/search', {
        params: { query: query, n_results: 6 }
      });
      setResults(response.data.results);
    } catch (error) {
      console.error("搜尋出錯：", error);
      alert("搜尋失敗！請檢查 backend.py 是否正在執行。");
    }
    setLoading(false);
  };

  return (
    <div className="App" style={{ padding: '40px', backgroundColor: '#f5f5f7', minHeight: '100vh' }}>
      <h1 style={{ marginBottom: '30px' }}>👗 CLIP 穿搭智慧搜尋</h1>
      
      <div style={{ marginBottom: '40px' }}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="例如：韓系深色穿搭、夏天碎花洋裝..."
          style={{ width: '400px', padding: '12px', borderRadius: '8px', border: '1px solid #ddd' }}
        />
        <button 
          onClick={handleSearch} 
          disabled={loading}
          style={{ padding: '12px 24px', marginLeft: '10px', backgroundColor: '#0071e3', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer' }}
        >
          {loading ? '分析中...' : '搜尋'}
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: '20px' }}>
        {results.map((fileName, index) => (
          <div key={index} style={{ backgroundColor: 'white', padding: '15px', borderRadius: '12px', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' }}>
            <img 
              src={`http://127.0.0.1:8000/static/${fileName}`} 
              alt="outfit" 
              style={{ width: '100%', height: '300px', objectFit: 'cover', borderRadius: '8px' }} 
            />
            <p style={{ marginTop: '10px', fontSize: '14px', color: '#666' }}>{fileName}</p>
          </div>
        ))}
      </div>

      {results.length === 0 && !loading && (
        <p style={{ color: '#999', marginTop: '50px' }}>輸入風格描述來開始搜尋吧！</p>
      )}
    </div>
  );
}

export default App;