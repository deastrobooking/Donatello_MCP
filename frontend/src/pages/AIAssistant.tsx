import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

interface ExecutionResult {
  stdout?: string;
  stderr?: string;
  returncode?: number;
  error?: string;
}

const AIAssistant: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'search' | 'files' | 'code'>('search');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  // Web Search State
  const [searchQuery, setSearchQuery] = useState('');
  const [searchCategory, setSearchCategory] = useState('');
  const [url, setUrl] = useState('');

  // File System State
  const [filePath, setFilePath] = useState('');
  const [fileContent, setFileContent] = useState('');
  const [dirPath, setDirPath] = useState('./');
  const [searchFileQuery, setSearchFileQuery] = useState('');

  // Code Execution State
  const [codeLanguage, setCodeLanguage] = useState<'python' | 'javascript' | 'shell'>('python');
  const [code, setCode] = useState('');

  const [searchHistory, setSearchHistory] = useState<any[]>([]);

  const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const loadSearchHistory = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE}/api/v1/search-history`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      const data = await response.json();
      setSearchHistory(data);
    } catch (error) {
      console.error('Failed to load search history:', error);
    }
  };

  useEffect(() => {
    loadSearchHistory();
  }, []);

  const handleWebSearch = async () => {
    if (!searchQuery.trim()) return;

    setLoading(true);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE}/tools/search_web`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          query: searchQuery,
          category: searchCategory || undefined
        }),
      });
      const data = await response.json();
      setResult(data);
      loadSearchHistory(); // Reload history after new search
    } catch (error) {
      console.error('Web search error:', error);
      setResult({ error: 'Failed to search web' });
    } finally {
      setLoading(false);
    }
  };

  const handleNavigateTo = async () => {
    if (!url.trim()) return;

    setLoading(true);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE}/tools/navigate_to`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ url: url }),
      });
      const data = await response.json();
      setResult(data);
      loadSearchHistory(); // Reload history
    } catch (error) {
      console.error('Navigate error:', error);
      setResult({ error: 'Failed to navigate to URL' });
    } finally {
      setLoading(false);
    }
  };

  const handleReadFile = async () => {
    setLoading(true);
    setResult(null);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE}/tools/read_file`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ path: filePath })
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      setResult({ error: String(error) });
    }
    setLoading(false);
  };

  const handleWriteFile = async () => {
    setLoading(true);
    setResult(null);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE}/tools/write_file`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ path: filePath, content: fileContent })
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      setResult({ error: String(error) });
    }
    setLoading(false);
  };

  const handleListDirectory = async () => {
    setLoading(true);
    setResult(null);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE}/tools/list_directory`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ path: dirPath })
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      setResult({ error: String(error) });
    }
    setLoading(false);
  };

  const handleExecuteCode = async () => {
    setLoading(true);
    setResult(null);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE}/tools/execute_code`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ language: codeLanguage, code })
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      setResult({ error: String(error) });
    }
    setLoading(false);
  };

  return (
    <div style={{ padding: '20px', maxWidth: '1200px', margin: '0 auto' }}>
      <div style={{ marginBottom: '20px' }}>
        <Link to="/dashboard" style={{ color: '#007bff', textDecoration: 'none' }}>
          ← Back to Dashboard
        </Link>
      </div>

      <h1 style={{ marginBottom: '10px' }}>AI Assistant - Tier 1 APIs</h1>
      <p style={{ color: '#666', marginBottom: '30px' }}>
        Test the powerful Tier 1 capabilities: Web Search, Filesystem Access, and Code Execution
      </p>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '20px', borderBottom: '2px solid #ddd' }}>
        {[
          { key: 'search', label: '🔍 Web Search' },
          { key: 'files', label: '📁 Filesystem' },
          { key: 'code', label: '⚡ Code Execution' }
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key as any)}
            style={{
              padding: '10px 20px',
              backgroundColor: activeTab === tab.key ? '#007bff' : 'transparent',
              color: activeTab === tab.key ? 'white' : '#666',
              border: 'none',
              borderBottom: activeTab === tab.key ? '2px solid #007bff' : 'none',
              cursor: 'pointer',
              fontWeight: activeTab === tab.key ? '600' : '400'
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Web Search Tab */}
      {activeTab === 'search' && (
        <div>
          <div style={{ marginBottom: '30px' }}>
            <h3>Search the Web</h3>
            <div style={{ display: 'flex', gap: '10px', marginBottom: '15px' }}>
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Enter search query..."
                style={{
                  padding: '8px',
                  borderRadius: '4px',
                  border: '1px solid #ccc',
                  marginRight: '8px',
                  flex: 1,
                }}
              />
              <input
                type="text"
                value={searchCategory}
                onChange={(e) => setSearchCategory(e.target.value)}
                placeholder="Category (optional)"
                style={{
                  padding: '8px',
                  borderRadius: '4px',
                  border: '1px solid #ccc',
                  marginRight: '8px',
                  width: '150px',
                }}
              />
              <button
                onClick={handleWebSearch}
                disabled={loading || !searchQuery}
                style={{
                  padding: '10px 20px',
                  backgroundColor: '#007bff',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: loading ? 'not-allowed' : 'pointer'
                }}
              >
                {loading ? 'Searching...' : 'Search'}
              </button>
            </div>
          </div>

          <div>
            <h3>Navigate to URL</h3>
            <div style={{ display: 'flex', gap: '10px' }}>
              <input
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="Enter URL..."
                style={{ flex: 1, padding: '10px', border: '1px solid #ddd', borderRadius: '4px' }}
              />
              <button
                onClick={handleNavigateTo}
                disabled={loading || !url}
                style={{
                  padding: '10px 20px',
                  backgroundColor: '#28a745',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: loading ? 'not-allowed' : 'pointer'
                }}
              >
                {loading ? 'Loading...' : 'Navigate'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Filesystem Tab */}
      {activeTab === 'files' && (
        <div>
          <div style={{ marginBottom: '30px' }}>
            <h3>Read File</h3>
            <div style={{ display: 'flex', gap: '10px' }}>
              <input
                type="text"
                value={filePath}
                onChange={(e) => setFilePath(e.target.value)}
                placeholder="File path (e.g., ./README.md)"
                style={{ flex: 1, padding: '10px', border: '1px solid #ddd', borderRadius: '4px' }}
              />
              <button
                onClick={handleReadFile}
                disabled={loading || !filePath}
                style={{
                  padding: '10px 20px',
                  backgroundColor: '#007bff',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: loading ? 'not-allowed' : 'pointer'
                }}
              >
                Read
              </button>
            </div>
          </div>

          <div style={{ marginBottom: '30px' }}>
            <h3>Write File</h3>
            <textarea
              value={fileContent}
              onChange={(e) => setFileContent(e.target.value)}
              placeholder="File content..."
              rows={6}
              style={{ width: '100%', padding: '10px', border: '1px solid #ddd', borderRadius: '4px', marginBottom: '10px' }}
            />
            <button
              onClick={handleWriteFile}
              disabled={loading || !filePath}
              style={{
                padding: '10px 20px',
                backgroundColor: '#28a745',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: loading ? 'not-allowed' : 'pointer'
              }}
            >
              Write to {filePath || 'file'}
            </button>
          </div>

          <div>
            <h3>List Directory</h3>
            <div style={{ display: 'flex', gap: '10px' }}>
              <input
                type="text"
                value={dirPath}
                onChange={(e) => setDirPath(e.target.value)}
                placeholder="Directory path (e.g., ./)"
                style={{ flex: 1, padding: '10px', border: '1px solid #ddd', borderRadius: '4px' }}
              />
              <button
                onClick={handleListDirectory}
                disabled={loading}
                style={{
                  padding: '10px 20px',
                  backgroundColor: '#17a2b8',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: loading ? 'not-allowed' : 'pointer'
                }}
              >
                List
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Code Execution Tab */}
      {activeTab === 'code' && (
        <div>
          <h3>Execute Code</h3>
          <div style={{ marginBottom: '15px' }}>
            <label style={{ display: 'block', marginBottom: '8px', fontWeight: '500' }}>Language</label>
            <select
              value={codeLanguage}
              onChange={(e) => setCodeLanguage(e.target.value as any)}
              style={{ width: '200px', padding: '10px', border: '1px solid #ddd', borderRadius: '4px' }}
            >
              <option value="python">Python</option>
              <option value="javascript">JavaScript (Node.js)</option>
              <option value="shell">Shell</option>
            </select>
          </div>
          <textarea
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder={`Enter ${codeLanguage} code...`}
            rows={12}
            style={{
              width: '100%',
              padding: '10px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              fontFamily: 'monospace',
              marginBottom: '10px'
            }}
          />
          <button
            onClick={handleExecuteCode}
            disabled={loading || !code}
            style={{
              padding: '10px 20px',
              backgroundColor: '#ffc107',
              color: '#000',
              border: 'none',
              borderRadius: '4px',
              cursor: loading ? 'not-allowed' : 'pointer',
              fontWeight: '600'
            }}
          >
            {loading ? 'Executing...' : '▶ Execute'}
          </button>
        </div>
      )}

      {/* Search History Display */}
      {activeTab === 'search' && searchHistory.length > 0 && (
        <div style={{ marginTop: '30px' }}>
          <h3>Search History</h3>
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {searchHistory.map((item, index) => (
              <li key={index} style={{ marginBottom: '10px', padding: '10px', border: '1px solid #eee', borderRadius: '4px' }}>
                <div style={{ fontWeight: 'bold' }}>{item.query}</div>
                {item.category && <div style={{ fontSize: '0.9em', color: '#555' }}>Category: {item.category}</div>}
                <div style={{ fontSize: '0.8em', color: '#777' }}>{new Date(item.timestamp).toLocaleString()}</div>
              </li>
            ))}
          </ul>
        </div>
      )}


      {/* Results Display */}
      {result && (
        <div style={{ marginTop: '30px' }}>
          <h3>Result</h3>
          <div style={{
            backgroundColor: result.error ? '#f8d7da' : '#d4edda',
            padding: '15px',
            borderRadius: '8px',
            border: `1px solid ${result.error ? '#f5c6cb' : '#c3e6cb'}`
          }}>
            <pre style={{
              margin: 0,
              whiteSpace: 'pre-wrap',
              wordWrap: 'break-word',
              fontFamily: 'monospace',
              fontSize: '13px'
            }}>
              {JSON.stringify(result, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};

export default AIAssistant;