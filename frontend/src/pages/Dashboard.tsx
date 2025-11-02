/**
 * Main dashboard page
 */
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { datasetApi, jobApi } from '../lib/api';
import { useAuthStore } from '../stores/authStore';

export const Dashboard: React.FC = () => {
  const user = useAuthStore((state) => state.user);
  const logout = useAuthStore((state) => state.logout);
  const [datasets, setDatasets] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [datasetsRes, jobsRes] = await Promise.all([
        datasetApi.list({ limit: 10 }),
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

  return (
    <div style={{ padding: '20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
        <h1>Donatello MCP Dashboard</h1>
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <span>Welcome, {user?.username}!</span>
          <button onClick={logout} style={{ padding: '8px 16px' }}>Logout</button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        <div>
          <h2>Recent Datasets</h2>
          {loading ? (
            <p>Loading...</p>
          ) : datasets.length > 0 ? (
            <ul style={{ listStyle: 'none', padding: 0 }}>
              {datasets.map((dataset: any) => (
                <li
                  key={dataset.id}
                  style={{
                    padding: '15px',
                    marginBottom: '10px',
                    background: '#f5f5f5',
                    borderRadius: '4px'
                  }}
                >
                  <Link to={`/datasets/${dataset.id}`}>
                    <strong>{dataset.name}</strong>
                  </Link>
                  <div style={{ fontSize: '12px', color: '#666', marginTop: '5px' }}>
                    {dataset.item_count} items • {dataset.status}
                  </div>
                </li>
              ))}
            </ul>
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
