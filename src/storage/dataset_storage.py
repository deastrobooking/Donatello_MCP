"""
Dataset storage in Parquet and JSONL formats
"""
import pandas as pd
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class DatasetStorage:
    """Storage manager for datasets in Parquet and JSONL formats"""
    
    def __init__(self, base_dir: str = "./data"):
        """
        Initialize dataset storage
        
        Args:
            base_dir: Base directory for storing datasets
        """
        self.base_dir = Path(base_dir)
        self.parquet_dir = self.base_dir / "parquet"
        self.jsonl_dir = self.base_dir / "jsonl"
        self.review_dir = self.base_dir / "review"
        
        # Create directories
        for directory in [self.parquet_dir, self.jsonl_dir, self.review_dir]:
            directory.mkdir(parents=True, exist_ok=True)
    
    def save_to_jsonl(
        self,
        data: List[Dict],
        filename: str,
        overwrite: bool = False
    ) -> str:
        """
        Save data to JSONL format
        
        Args:
            data: List of dictionaries to save
            filename: Output filename (without extension)
            overwrite: Whether to overwrite existing file
            
        Returns:
            Path to saved file
        """
        file_path = self.jsonl_dir / f"{filename}.jsonl"
        
        if file_path.exists() and not overwrite:
            # Append timestamp to avoid overwriting
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = self.jsonl_dir / f"{filename}_{timestamp}.jsonl"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        
        return str(file_path)
    
    def save_to_parquet(
        self,
        data: List[Dict],
        filename: str,
        compression: str = "zstd",
        overwrite: bool = False
    ) -> str:
        """
        Save data to Parquet format
        
        Args:
            data: List of dictionaries to save
            filename: Output filename (without extension)
            compression: Compression algorithm (zstd, gzip, snappy)
            overwrite: Whether to overwrite existing file
            
        Returns:
            Path to saved file
        """
        file_path = self.parquet_dir / f"{filename}.parquet"
        
        if file_path.exists() and not overwrite:
            # Append timestamp to avoid overwriting
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = self.parquet_dir / f"{filename}_{timestamp}.parquet"
        
        df = pd.DataFrame(data)
        df.to_parquet(file_path, compression=compression, index=False)
        
        return str(file_path)
    
    def save_both_formats(
        self,
        data: List[Dict],
        filename: str,
        compression: str = "zstd"
    ) -> Dict[str, str]:
        """
        Save data in both Parquet and JSONL formats
        
        Args:
            data: List of dictionaries to save
            filename: Output filename (without extension)
            compression: Compression for Parquet
            
        Returns:
            Dictionary with paths to both files
        """
        return {
            "parquet": self.save_to_parquet(data, filename, compression),
            "jsonl": self.save_to_jsonl(data, filename)
        }
    
    def load_from_jsonl(self, file_path: str) -> List[Dict]:
        """
        Load data from JSONL file
        
        Args:
            file_path: Path to JSONL file
            
        Returns:
            List of dictionaries
        """
        data = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                data.append(json.loads(line.strip()))
        return data
    
    def load_from_parquet(self, file_path: str) -> List[Dict]:
        """
        Load data from Parquet file
        
        Args:
            file_path: Path to Parquet file
            
        Returns:
            List of dictionaries
        """
        df = pd.read_parquet(file_path)
        return df.to_dict('records')
    
    def save_for_review(
        self,
        data: List[Dict],
        dataset_name: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Save dataset to review directory with metadata
        
        Args:
            data: List of dictionaries to save
            dataset_name: Name of the dataset
            metadata: Optional metadata about the dataset
            
        Returns:
            Path to review file
        """
        review_file = self.review_dir / f"{dataset_name}_review.json"
        
        review_data = {
            "dataset_name": dataset_name,
            "created_at": datetime.utcnow().isoformat(),
            "status": "pending_review",
            "metadata": metadata or {},
            "data": data,
            "approved": False
        }
        
        with open(review_file, 'w', encoding='utf-8') as f:
            json.dump(review_data, f, indent=2, ensure_ascii=False)
        
        return str(review_file)
    
    def list_pending_reviews(self) -> List[Dict]:
        """
        List all datasets pending review
        
        Returns:
            List of pending review files with basic info
        """
        pending = []
        for file_path in self.review_dir.glob("*_review.json"):
            with open(file_path, 'r') as f:
                data = json.load(f)
                if data.get("status") == "pending_review":
                    pending.append({
                        "file_path": str(file_path),
                        "dataset_name": data.get("dataset_name"),
                        "created_at": data.get("created_at"),
                        "num_items": len(data.get("data", []))
                    })
        return pending
    
    def approve_dataset(
        self,
        review_file: str,
        save_format: str = "both"
    ) -> Dict[str, str]:
        """
        Approve a dataset and save to final storage
        
        Args:
            review_file: Path to review file
            save_format: Format to save ('parquet', 'jsonl', 'both')
            
        Returns:
            Dictionary with paths to saved files
        """
        with open(review_file, 'r') as f:
            review_data = json.load(f)
        
        review_data["status"] = "approved"
        review_data["approved"] = True
        review_data["approved_at"] = datetime.utcnow().isoformat()
        
        # Save updated review file
        with open(review_file, 'w') as f:
            json.dump(review_data, f, indent=2, ensure_ascii=False)
        
        # Save to final storage
        dataset_name = review_data["dataset_name"]
        data = review_data["data"]
        
        result = {}
        if save_format in ["parquet", "both"]:
            result["parquet"] = self.save_to_parquet(data, dataset_name, overwrite=True)
        if save_format in ["jsonl", "both"]:
            result["jsonl"] = self.save_to_jsonl(data, dataset_name, overwrite=True)
        
        return result
