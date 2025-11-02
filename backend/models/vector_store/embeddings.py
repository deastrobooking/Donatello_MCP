"""
Vector embeddings models for dataset compliance checking
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from backend.database.connection import Base


class DatasetEmbedding(Base):
    """Vector embeddings for dataset items for semantic search and compliance"""
    __tablename__ = "dataset_embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    item_index = Column(Integer, nullable=False)  # Index within the dataset
    
    # Content and metadata
    content = Column(Text, nullable=False)  # Full text content
    content_type = Column(String, nullable=False)  # "code", "text", "table", "metadata"
    
    # Vector embedding (1536 dimensions for OpenAI text-embedding-3-small)
    embedding = Column(Vector(1536), nullable=False)
    
    # Embedding metadata
    model_name = Column(String, default="text-embedding-3-small", nullable=False)
    tokens = Column(Integer, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    dataset = relationship("Dataset")
    
    def __repr__(self):
        return f"<DatasetEmbedding dataset={self.dataset_id} item={self.item_index}>"


class ComplianceCheck(Base):
    """LLM-powered compliance checks for dataset items"""
    __tablename__ = "compliance_checks"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    item_index = Column(Integer, nullable=False)
    
    # Compliance status
    is_compliant = Column(Boolean, default=False, nullable=False)
    compliance_score = Column(Float, nullable=False)  # 0.0 to 1.0
    
    # Check results
    issues_found = Column(JSON, nullable=True)  # List of compliance issues
    recommendations = Column(JSON, nullable=True)  # Suggested fixes
    similar_items = Column(JSON, nullable=True)  # IDs of similar compliant items
    
    # LLM metadata
    model_used = Column(String, nullable=False)
    prompt_tokens = Column(Integer, nullable=False)
    completion_tokens = Column(Integer, nullable=False)
    
    # Check details
    check_type = Column(String, nullable=False)  # "quality", "format", "content", "licensing"
    criteria = Column(JSON, nullable=False)  # Compliance criteria used
    
    # Performed by
    checked_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    auto_checked = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    dataset = relationship("Dataset")
    checked_by = relationship("User")
    
    def __repr__(self):
        return f"<ComplianceCheck dataset={self.dataset_id} item={self.item_index} compliant={self.is_compliant}>"
