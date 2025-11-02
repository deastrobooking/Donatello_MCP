
import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { datasetApi } from '../lib/api';

export const DatasetDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [dataset, setDataset] = useState<any>(null);
  const [comments, setComments] = useState<any[]>([]);
  const [newComment, setNewComment] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadDataset();
  }, [id]);

  const loadDataset = async () => {
    try {
      const [datasetRes, commentsRes] = await Promise.all([
        datasetApi.get(Number(id)),
        datasetApi.getComments(Number(id))
      ]);
      setDataset(datasetRes.data);
      setComments(commentsRes.data);
    } catch (err: any) {
      setError('Failed to load dataset');
    } finally {
      setLoading(false);
    }
  };

  const handleAddComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newComment.trim()) return;

    try {
      await datasetApi.addComment(Number(id), { content: newComment });
      setNewComment('');
      loadDataset();
    } catch (err: any) {
      setError('Failed to add comment');
    }
  };

  if (loading) {
    return <div style={{ padding: '20px' }}>Loading...</div>;
  }

  if (error || !dataset) {
    return (
      <div style={{ padding: '20px' }}>
        <div style={{ color: 'red', marginBottom: '20px' }}>{error || 'Dataset not found'}</div>
        <Link to="/dashboard">← Back to Dashboard</Link>
      </div>
    );
  }

  return (
    <div style={{ padding: '20px', maxWidth: '1200px', margin: '0 auto' }}>
      <div style={{ marginBottom: '20px' }}>
        <Link to="/dashboard" style={{ color: '#007bff', textDecoration: 'none' }}>
          ← Back to Dashboard
        </Link>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '30px' }}>
        <div>
          <h1 style={{ marginBottom: '10px' }}>{dataset.name}</h1>
          {dataset.description && (
            <p style={{ color: '#666', marginBottom: '10px' }}>{dataset.description}</p>
          )}
          <div style={{ display: 'flex', gap: '15px', fontSize: '14px', color: '#666' }}>
            <span>Type: <strong>{dataset.dataset_type}</strong></span>
            <span>Status: <strong>{dataset.status}</strong></span>
            <span>Items: <strong>{dataset.item_count}</strong></span>
          </div>
        </div>
        <span style={{
          padding: '6px 12px',
          backgroundColor: dataset.status === 'active' ? '#d4edda' : '#fff3cd',
          color: dataset.status === 'active' ? '#155724' : '#856404',
          borderRadius: '4px',
          fontSize: '14px',
          fontWeight: '500'
        }}>
          {dataset.status}
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '30px' }}>
        <div>
          <h2 style={{ marginBottom: '15px' }}>Dataset Information</h2>
          <div style={{
            backgroundColor: '#f8f9fa',
            padding: '20px',
            borderRadius: '8px',
            marginBottom: '20px'
          }}>
            <div style={{ marginBottom: '15px' }}>
              <strong>Created:</strong> {new Date(dataset.created_at).toLocaleString()}
            </div>
            <div style={{ marginBottom: '15px' }}>
              <strong>Last Updated:</strong> {new Date(dataset.updated_at).toLocaleString()}
            </div>
            {dataset.source_info && (
              <div>
                <strong>Source:</strong>
                <pre style={{
                  backgroundColor: '#fff',
                  padding: '10px',
                  borderRadius: '4px',
                  marginTop: '5px',
                  overflow: 'auto'
                }}>
                  {JSON.stringify(dataset.source_info, null, 2)}
                </pre>
              </div>
            )}
          </div>

          <h2 style={{ marginBottom: '15px' }}>Comments ({comments.length})</h2>
          <div style={{ marginBottom: '20px' }}>
            {comments.map((comment: any) => (
              <div
                key={comment.id}
                style={{
                  backgroundColor: '#f8f9fa',
                  padding: '15px',
                  borderRadius: '4px',
                  marginBottom: '10px'
                }}
              >
                <div style={{ fontSize: '14px', marginBottom: '8px' }}>
                  <strong>{comment.user?.username || 'Unknown'}</strong>
                  <span style={{ color: '#666', marginLeft: '10px' }}>
                    {new Date(comment.created_at).toLocaleString()}
                  </span>
                </div>
                <div>{comment.content}</div>
              </div>
            ))}
          </div>

          <form onSubmit={handleAddComment}>
            <textarea
              value={newComment}
              onChange={(e) => setNewComment(e.target.value)}
              placeholder="Add a comment..."
              rows={3}
              style={{
                width: '100%',
                padding: '10px',
                border: '1px solid #ddd',
                borderRadius: '4px',
                marginBottom: '10px'
              }}
            />
            <button
              type="submit"
              style={{
                padding: '10px 20px',
                backgroundColor: '#007bff',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Add Comment
            </button>
          </form>
        </div>

        <div>
          <h2 style={{ marginBottom: '15px' }}>Actions</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <button
              style={{
                padding: '10px',
                backgroundColor: '#28a745',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Download Dataset
            </button>
            <button
              style={{
                padding: '10px',
                backgroundColor: '#17a2b8',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Run Analysis
            </button>
            <button
              style={{
                padding: '10px',
                backgroundColor: '#ffc107',
                color: '#000',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Export to Parquet
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
