
import React, { useState } from 'react';
import { api } from '../lib/api';

interface Method {
  name: string;
  description: string;
  requires_source: boolean;
  params: string[];
}

export default function SyntheticDatasets() {
  const [methods, setMethods] = useState<Method[]>([]);
  const [selectedMethod, setSelectedMethod] = useState<string>('sklearn');
  const [datasetName, setDatasetName] = useState<string>('');
  const [numRows, setNumRows] = useState<number>(1000);
  const [generating, setGenerating] = useState<boolean>(false);
  const [result, setResult] = useState<any>(null);

  React.useEffect(() => {
    loadMethods();
  }, []);

  const loadMethods = async () => {
    try {
      const response = await api.get('/synthetic/methods');
      setMethods(response.data.methods);
    } catch (error) {
      console.error('Failed to load methods:', error);
    }
  };

  const generateFromTemplate = async (templateName: string) => {
    setGenerating(true);
    setResult(null);
    try {
      const response = await api.post(`/synthetic/templates/${templateName}`, null, {
        params: { num_rows: numRows }
      });
      setResult(response.data);
      alert(`Dataset created: ${response.data.name}`);
    } catch (error: any) {
      alert(`Generation failed: ${error.response?.data?.detail || error.message}`);
    } finally {
      setGenerating(false);
    }
  };

  const generateCustom = async () => {
    if (!datasetName.trim()) {
      alert('Please enter a dataset name');
      return;
    }

    setGenerating(true);
    setResult(null);
    
    let params: any = { num_rows: numRows };
    
    if (selectedMethod === 'sklearn') {
      params = {
        ...params,
        type: 'classification',
        n_features: 20,
        n_informative: 15,
        n_classes: 2
      };
    } else if (selectedMethod === 'timeseries') {
      params = {
        ...params,
        freq: 'H',
        trend: 0.1,
        amplitude: 10,
        period: 24,
        noise: 2,
        baseline: 100
      };
    } else if (selectedMethod === 'faker') {
      params = {
        ...params,
        schema: {
          id: 'random_int',
          name: 'name',
          email: 'email',
          company: 'company'
        }
      };
    }

    try {
      const response = await api.post('/synthetic/generate', {
        name: datasetName,
        category: 'Synthetic',
        method: selectedMethod,
        params: params
      });
      setResult(response.data);
      alert(`Dataset created: ${response.data.name}`);
    } catch (error: any) {
      alert(`Generation failed: ${error.response?.data?.detail || error.message}`);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div style={{ padding: '20px' }}>
      <h1>Generate Synthetic Datasets</h1>
      
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '30px', marginTop: '20px' }}>
        {/* Templates */}
        <div>
          <h2>Quick Templates</h2>
          <p style={{ color: '#666', marginBottom: '15px' }}>
            Pre-configured datasets for common scenarios
          </p>
          
          <div style={{ marginBottom: '15px' }}>
            <label style={{ display: 'block', marginBottom: '5px', fontWeight: '500' }}>
              Number of rows:
            </label>
            <input
              type="number"
              value={numRows}
              onChange={(e) => setNumRows(parseInt(e.target.value) || 1000)}
              min="100"
              max="1000000"
              style={{ padding: '8px', border: '1px solid #ccc', borderRadius: '4px', width: '100%' }}
            />
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <button
              onClick={() => generateFromTemplate('classification_balanced')}
              disabled={generating}
              style={{
                padding: '12px',
                backgroundColor: '#4CAF50',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: generating ? 'not-allowed' : 'pointer',
                textAlign: 'left'
              }}
            >
              <strong>Balanced Classification</strong>
              <div style={{ fontSize: '12px', marginTop: '4px' }}>
                Binary classification with 20 features
              </div>
            </button>

            <button
              onClick={() => generateFromTemplate('customer_data')}
              disabled={generating}
              style={{
                padding: '12px',
                backgroundColor: '#2196F3',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: generating ? 'not-allowed' : 'pointer',
                textAlign: 'left'
              }}
            >
              <strong>Customer Data</strong>
              <div style={{ fontSize: '12px', marginTop: '4px' }}>
                Realistic names, emails, addresses, companies
              </div>
            </button>

            <button
              onClick={() => generateFromTemplate('timeseries_daily')}
              disabled={generating}
              style={{
                padding: '12px',
                backgroundColor: '#FF9800',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: generating ? 'not-allowed' : 'pointer',
                textAlign: 'left'
              }}
            >
              <strong>Daily Time Series</strong>
              <div style={{ fontSize: '12px', marginTop: '4px' }}>
                Trend + weekly seasonality + noise
              </div>
            </button>
          </div>
        </div>

        {/* Custom Generation */}
        <div>
          <h2>Custom Generation</h2>
          <p style={{ color: '#666', marginBottom: '15px' }}>
            Build your own synthetic dataset
          </p>

          <div style={{ marginBottom: '15px' }}>
            <label style={{ display: 'block', marginBottom: '5px', fontWeight: '500' }}>
              Dataset Name:
            </label>
            <input
              type="text"
              value={datasetName}
              onChange={(e) => setDatasetName(e.target.value)}
              placeholder="My Synthetic Dataset"
              style={{ padding: '8px', border: '1px solid #ccc', borderRadius: '4px', width: '100%' }}
            />
          </div>

          <div style={{ marginBottom: '15px' }}>
            <label style={{ display: 'block', marginBottom: '5px', fontWeight: '500' }}>
              Method:
            </label>
            <select
              value={selectedMethod}
              onChange={(e) => setSelectedMethod(e.target.value)}
              style={{ padding: '8px', border: '1px solid #ccc', borderRadius: '4px', width: '100%' }}
            >
              {methods.map((method) => (
                <option key={method.name} value={method.name}>
                  {method.name} - {method.description}
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={generateCustom}
            disabled={generating}
            style={{
              padding: '12px 24px',
              backgroundColor: '#9C27B0',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: generating ? 'not-allowed' : 'pointer',
              width: '100%',
              fontWeight: '600'
            }}
          >
            {generating ? 'Generating...' : 'Generate Dataset'}
          </button>
        </div>
      </div>

      {/* Result Display */}
      {result && (
        <div style={{
          marginTop: '30px',
          padding: '20px',
          backgroundColor: '#f5f5f5',
          borderRadius: '8px'
        }}>
          <h3>Generation Complete ✓</h3>
          <p><strong>Dataset ID:</strong> {result.dataset_id}</p>
          <p><strong>Name:</strong> {result.name}</p>
          <p><strong>Status:</strong> {result.status}</p>
          {result.stats && (
            <div style={{ marginTop: '10px' }}>
              <strong>Statistics:</strong>
              <pre style={{ backgroundColor: 'white', padding: '10px', borderRadius: '4px', overflow: 'auto' }}>
                {JSON.stringify(result.stats, null, 2)}
              </pre>
            </div>
          )}
        </div>
      )}

      {/* Method Descriptions */}
      <div style={{ marginTop: '40px' }}>
        <h2>Available Methods</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '15px', marginTop: '15px' }}>
          {methods.map((method) => (
            <div key={method.name} style={{
              padding: '15px',
              border: '1px solid #ddd',
              borderRadius: '8px',
              backgroundColor: 'white'
            }}>
              <h3 style={{ margin: '0 0 8px 0', color: '#333' }}>{method.name}</h3>
              <p style={{ margin: '0 0 8px 0', fontSize: '14px', color: '#666' }}>
                {method.description}
              </p>
              <div style={{ fontSize: '12px', color: '#999' }}>
                {method.requires_source ? '📁 Requires source data' : '⚡ Standalone generation'}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
