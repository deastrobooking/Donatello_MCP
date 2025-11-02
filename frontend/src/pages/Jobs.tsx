import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { jobApi } from '../lib/api';

// Define the Job type for better type safety
interface Job {
  id: number;
  job_type: string;
  status: 'completed' | 'running' | 'pending' | 'failed' | 'queued' | 'cancelled';
  created_at: string;
  progress?: number;
  result?: any;
  error?: string;
}

const Jobs: React.FC = () => {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('all');

  useEffect(() => {
    loadJobs();
    // Auto-refresh every 5 seconds for active jobs
    const interval = setInterval(() => {
      if (jobs.some(j => j.status === 'running' || j.status === 'queued')) {
        loadJobs();
      }
    }, 5000);
    return () => clearInterval(interval);
  }, [jobs]);

  const loadJobs = async () => {
    try {
      const params = filter !== 'all' ? { status: filter } : {};
      const response = await jobApi.list(params);
      setJobs(response.data);
    } catch (error) {
      console.error('Failed to load jobs:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCancelJob = async (jobId: number) => {
    try {
      await jobApi.cancel(jobId);
      loadJobs();
    } catch (error) {
      console.error('Failed to cancel job:', error);
    }
  };

  const getStatusColor = (status: Job['status']) => {
    switch (status) {
      case 'completed': return '#28a745';
      case 'running': return '#007bff';
      case 'pending': return '#ffc107';
      case 'failed': return '#dc3545';
      case 'cancelled': return '#6c757d';
      default: return '#6c757d';
    }
  };

  return (
    <div style={{ padding: '20px', maxWidth: '1200px', margin: '0 auto' }}>
      <div style={{ marginBottom: '20px' }}>
        <Link to="/dashboard" style={{ color: '#007bff', textDecoration: 'none' }}>
          ← Back to Dashboard
        </Link>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
        <h1>Job Queue</h1>
        <div style={{ display: 'flex', gap: '10px' }}>
          {['all', 'pending', 'running', 'completed', 'failed', 'queued'].map((status) => (
            <button
              key={status}
              onClick={() => setFilter(status)}
              style={{
                padding: '8px 16px',
                backgroundColor: filter === status ? '#007bff' : '#f8f9fa',
                color: filter === status ? 'white' : '#333',
                border: '1px solid #ddd',
                borderRadius: '4px',
                cursor: 'pointer',
                textTransform: 'capitalize'
              }}
            >
              {status}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <p>Loading jobs...</p>
      ) : jobs.length === 0 ? (
        <div style={{
          textAlign: 'center',
          padding: '60px 20px',
          backgroundColor: '#f8f9fa',
          borderRadius: '8px'
        }}>
          <p style={{ fontSize: '18px', color: '#666' }}>No jobs found</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
          {jobs.map((job: Job) => (
            <div
              key={job.id}
              style={{
                backgroundColor: 'white',
                border: '1px solid #ddd',
                borderRadius: '8px',
                padding: '20px'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '15px' }}>
                <div>
                  <h3 style={{ marginBottom: '5px' }}>{job.job_type.replace(/_/g, ' ').replace(/\b\w/g, (l: string) => l.toUpperCase())}</h3>
                  <div style={{ fontSize: '14px', color: '#666' }}>
                    Job ID: {job.id} • Created: {new Date(job.created_at).toLocaleString()}
                  </div>
                </div>
                <span style={{
                  padding: '6px 12px',
                  backgroundColor: getStatusColor(job.status),
                  color: 'white',
                  borderRadius: '4px',
                  fontSize: '14px',
                  fontWeight: '500'
                }}>
                  {job.status.toUpperCase()}
                </span>
              </div>

              {job.progress !== undefined && (
                <div style={{ marginBottom: '15px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px' }}>
                    <span style={{ fontSize: '14px', color: '#666' }}>Progress</span>
                    <span style={{ fontSize: '14px', fontWeight: '500' }}>{job.progress}%</span>
                  </div>
                  <div style={{
                    width: '100%',
                    height: '8px',
                    backgroundColor: '#e9ecef',
                    borderRadius: '4px',
                    overflow: 'hidden'
                  }}>
                    <div style={{
                      width: `${job.progress}%`,
                      height: '100%',
                      backgroundColor: '#007bff',
                      transition: 'width 0.3s ease'
                    }} />
                  </div>
                </div>
              )}

              {job.result && (
                <div style={{
                  backgroundColor: '#f8f9fa',
                  padding: '10px',
                  borderRadius: '4px',
                  marginBottom: '15px',
                  fontSize: '14px'
                }}>
                  <strong>Result:</strong>
                  <pre style={{ margin: '5px 0 0 0', overflow: 'auto' }}>
                    {JSON.stringify(job.result, null, 2)}
                  </pre>
                </div>
              )}

              {job.error && (
                <div style={{
                  backgroundColor: '#f8d7da',
                  padding: '10px',
                  borderRadius: '4px',
                  marginBottom: '15px',
                  color: '#721c24',
                  fontSize: '14px'
                }}>
                  <strong>Error:</strong> {job.error}
                </div>
              )}

              {(job.status === 'pending' || job.status === 'running') && (
                <button
                  onClick={() => handleCancelJob(job.id)}
                  style={{
                    padding: '8px 16px',
                    backgroundColor: '#dc3545',
                    color: 'white',
                    border: 'none',
                    borderRadius: '4px',
                    cursor: 'pointer'
                  }}
                >
                  Cancel Job
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default Jobs;