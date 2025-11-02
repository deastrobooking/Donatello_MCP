/**
 * Main dashboard page
 */
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { datasetApi, jobApi } from '../lib/api';
import { useAuthStore } from '../stores/authStore';

export const Dashboard: React.FC = () => {
  const { user, logout } = useAuthStore();
  const [datasets, setDatasets] = useState<any[]>([]);
  const [jobs, setJobs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [expandedCategories, setExpandedCategories] = useState<Set<string>>(new Set(['Uncategorized']));
  const [categoryFilter, setCategoryFilter] = useState<string>('');


  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [datasetsRes, jobsRes] = await Promise.all([
        datasetApi.list({ limit: 100 }),
        jobApi.list({ limit: 10 })
      ]);
      setDatasets(datasetsRes.data);
      setJobs(jobsRes.data);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Group datasets by category
  const datasetsByCategory = datasets.reduce((acc: any, dataset: any) => {
    const category = dataset.category || 'Uncategorized';
    if (!acc[category]) {
      acc[category] = [];
    }
    acc[category].push(dataset);
    return acc;
  }, {});

  const toggleCategory = (category: string) => {
    const newExpanded = new Set(expandedCategories);
    if (newExpanded.has(category)) {
      newExpanded.delete(category);
    } else {
      newExpanded.add(category);
    }
    setExpandedCategories(newExpanded);
  };

  // Filter datasets by category name
  const filteredDatasetsByCategory = Object.entries(datasetsByCategory)
    .filter(([category]) => 
      categoryFilter === '' || category.toLowerCase().includes(categoryFilter.toLowerCase())
    );

  return (
    <div style={{ padding: '20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
        <div>
          <h1>Donatello MCP Dashboard</h1>
          <p style={{ color: '#666' }}>Role: {user?.role}</p>
        </div>
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <Link
            to="/ai-assistant"
            style={{
              padding: '10px 20px',
              backgroundColor: '#ffc107',
              color: '#000',
              textDecoration: 'none',
              borderRadius: '4px',
              fontWeight: '500'
            }}
          >
            ⚡ AI Assistant
          </Link>
          <Link
            to="/datasets/new"
            style={{
              padding: '10px 20px',
              backgroundColor: '#007bff',
              color: 'white',
              textDecoration: 'none',
              borderRadius: '4px',
              fontWeight: '500'
            }}
          >
            + New Dataset
          </Link>
          <button onClick={logout} style={{ padding: '8px 16px' }}>Logout</button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        <div>
          <h2>Datasets</h2>
          <div style={{ marginBottom: '15px', display: 'flex', alignItems: 'center', gap: '10px' }}>
            <input
              type="text"
              placeholder="Search by category..."
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              style={{ 
                padding: '8px 12px', 
                border: '1px solid #ccc', 
                borderRadius: '4px', 
                flexGrow: 1 
              }}
            />
            {categoryFilter && (
              <button onClick={() => setCategoryFilter('')} style={{ padding: '8px 12px', cursor: 'pointer', border: 'none', background: 'none', color: '#666' }}>
                Clear
              </button>
            )}
          </div>
          {loading ? (
            <p>Loading...</p>
          ) : datasets.length > 0 ? (
            <div>
              {filteredDatasetsByCategory
                .sort(([a], [b]) => {
                  // Sort: Uncategorized last, others alphabetically
                  if (a === 'Uncategorized') return 1;
                  if (b === 'Uncategorized') return -1;
                  return a.localeCompare(b);
                })
                .map(([category, categoryDatasets]: [string, any]) => {
                  const isExpanded = expandedCategories.has(category);
                  return (
                    <div key={category} style={{ marginBottom: '15px' }}>
                      <div
                        onClick={() => toggleCategory(category)}
                        style={{ 
                          fontSize: '16px', 
                          fontWeight: '600',
                          color: '#333', 
                          marginBottom: '10px',
                          padding: '10px',
                          backgroundColor: '#f8f9fa',
                          borderRadius: '4px',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '8px',
                          userSelect: 'none'
                        }}
                      >
                        <span style={{ fontSize: '18px' }}>
                          {isExpanded ? '📂' : '📁'}
                        </span>
                        <span>{category}</span>
                        <span style={{ 
                          marginLeft: 'auto',
                          fontSize: '12px',
                          color: '#6c757d',
                          backgroundColor: '#e9ecef',
                          padding: '2px 8px',
                          borderRadius: '12px'
                        }}>
                          {categoryDatasets.length}
                        </span>
                      </div>

                      {isExpanded && (
                        <ul style={{ listStyle: 'none', padding: '0 0 0 20px' }}>
                          {categoryDatasets.map((dataset: any) => (
                            <li
                              key={dataset.id}
                              style={{
                                padding: '12px 15px',
                                marginBottom: '8px',
                                background: '#ffffff',
                                border: '1px solid #e9ecef',
                                borderRadius: '4px',
                                transition: 'box-shadow 0.2s'
                              }}
                              onMouseEnter={(e) => e.currentTarget.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)'}
                              onMouseLeave={(e) => e.currentTarget.style.boxShadow = 'none'}
                            >
                              <Link to={`/datasets/${dataset.id}`} style={{ textDecoration: 'none', color: '#007bff' }}>
                                <strong>{dataset.name}</strong>
                              </Link>
                              {dataset.description && (
                                <div style={{ fontSize: '13px', color: '#6c757d', marginTop: '4px' }}>
                                  {dataset.description.substring(0, 100)}{dataset.description.length > 100 ? '...' : ''}
                                </div>
                              )}
                              <div style={{ fontSize: '12px', color: '#6c757d', marginTop: '6px', display: 'flex', gap: '12px' }}>
                                <span>📊 {dataset.item_count} items</span>
                                <span style={{
                                  padding: '1px 6px',
                                  backgroundColor: 
                                    dataset.status === 'approved' ? '#d4edda' :
                                    dataset.status === 'review' ? '#fff3cd' :
                                    '#f8d7da',
                                  color:
                                    dataset.status === 'approved' ? '#155724' :
                                    dataset.status === 'review' ? '#856404' :
                                    '#721c24',
                                  borderRadius: '3px'
                                }}>
                                  {dataset.status}
                                </span>
                                <span>🔧 {dataset.dataset_type}</span>
                              </div>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  );
                })}
            </div>
          ) : (
            <p>No datasets yet. Create your first one!</p>
          )}
          <Link to="/datasets/new" style={{ display: 'inline-block', marginTop: '10px', padding: '10px 20px', background: '#007bff', color: 'white', textDecoration: 'none', borderRadius: '4px' }}>
            Create Dataset
          </Link>
        </div>

        <div>
          <h2>Recent Jobs</h2>
          {loading ? (
            <p>Loading...</p>
          ) : jobs.length > 0 ? (
            <ul style={{ listStyle: 'none', padding: 0 }}>
              {jobs.map((job: any) => (
                <li
                  key={job.id}
                  style={{
                    padding: '15px',
                    marginBottom: '10px',
                    background: '#f5f5f5',
                    borderRadius: '4px'
                  }}
                >
                  <div><strong>{job.job_type}</strong></div>
                  <div style={{ fontSize: '12px', color: '#666', marginTop: '5px' }}>
                    {job.status} • {job.progress}% complete
                  </div>
                </li>
              ))}
            </ul>
          ) : (
            <p>No jobs running.</p>
          )}
        </div>
      </div>
    </div>
  );
};