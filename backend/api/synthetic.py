
"""
Synthetic dataset generation API endpoints
"""
from typing import Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from backend.database.connection import get_db
from backend.models.user import User
from backend.models.dataset import Dataset, DatasetStatus, DatasetType
from backend.auth.security import get_current_active_user
from backend.auth.permissions import require_collector
from src.processors.synthetic_generator import SyntheticGenerator
from datetime import datetime

router = APIRouter(prefix="/synthetic", tags=["synthetic"])

class SyntheticRequest(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = "Synthetic"
    method: str  # 'copula', 'ctgan', 'sklearn', 'timeseries', 'faker'
    params: Dict

@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_synthetic_dataset(
    request: SyntheticRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_collector)
):
    """Generate a synthetic dataset"""
    try:
        generator = SyntheticGenerator()
        
        # Create dataset entry
        new_dataset = Dataset(
            name=request.name,
            description=request.description or f"Synthetic dataset using {request.method}",
            category=request.category,
            dataset_type=DatasetType.CUSTOM,
            source_info={
                "method": request.method,
                "params": request.params,
                "synthetic": True
            },
            created_by_id=current_user.id,
            status=DatasetStatus.PENDING
        )
        
        db.add(new_dataset)
        db.commit()
        db.refresh(new_dataset)
        
        # Generate the dataset
        output_path = f"./data/synthetic/dataset_{new_dataset.id}"
        result = await generator.generate(
            method=request.method,
            params=request.params,
            output_path=output_path
        )
        
        # Update dataset with results
        new_dataset.parquet_path = result.get("parquet_path")
        new_dataset.jsonl_path = result.get("jsonl_path")
        new_dataset.item_count = result.get("rows", 0)
        new_dataset.status = DatasetStatus.REVIEW
        
        db.commit()
        db.refresh(new_dataset)
        
        return {
            "dataset_id": new_dataset.id,
            "name": new_dataset.name,
            "status": new_dataset.status,
            "stats": result.get("stats"),
            "paths": {
                "parquet": result.get("parquet_path"),
                "jsonl": result.get("jsonl_path")
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate synthetic dataset: {str(e)}"
        )

@router.get("/methods")
async def list_methods(current_user: User = Depends(get_current_active_user)):
    """List available synthetic generation methods"""
    return {
        "methods": [
            {
                "name": "copula",
                "description": "Gaussian Copula - learns distributions from source data",
                "requires_source": True,
                "params": ["source_data", "num_rows", "enforce_min_max"]
            },
            {
                "name": "ctgan",
                "description": "Conditional GAN - for mixed-type tabular data",
                "requires_source": True,
                "params": ["source_data", "num_rows", "epochs"]
            },
            {
                "name": "sklearn",
                "description": "Sklearn generators - quick baseline datasets",
                "requires_source": False,
                "params": ["type", "num_rows", "n_features", "n_classes"]
            },
            {
                "name": "timeseries",
                "description": "Time series with ARIMA or patterns",
                "requires_source": False,
                "params": ["num_rows", "freq", "trend", "amplitude", "period"]
            },
            {
                "name": "faker",
                "description": "Realistic fake data (names, addresses, etc.)",
                "requires_source": False,
                "params": ["num_rows", "schema"]
            }
        ]
    }

@router.post("/templates/{template_name}")
async def generate_from_template(
    template_name: str,
    num_rows: int = 1000,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_collector)
):
    """Generate dataset from predefined template"""
    templates = {
        "classification_balanced": {
            "method": "sklearn",
            "params": {
                "type": "classification",
                "num_rows": num_rows,
                "n_features": 20,
                "n_informative": 15,
                "n_classes": 2
            }
        },
        "classification_imbalanced": {
            "method": "sklearn",
            "params": {
                "type": "classification",
                "num_rows": num_rows,
                "n_features": 20,
                "n_informative": 15,
                "n_classes": 3,
                "weights": [0.7, 0.2, 0.1]
            }
        },
        "customer_data": {
            "method": "faker",
            "params": {
                "num_rows": num_rows,
                "schema": {
                    "customer_id": "random_int",
                    "name": "name",
                    "email": "email",
                    "phone": "phone_number",
                    "address": "address",
                    "company": "company",
                    "registration_date": "date_this_decade"
                }
            }
        },
        "timeseries_daily": {
            "method": "timeseries",
            "params": {
                "num_rows": num_rows,
                "freq": "D",
                "trend": 0.05,
                "amplitude": 20,
                "period": 7,
                "noise": 5,
                "baseline": 100
            }
        }
    }
    
    if template_name not in templates:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template not found. Available: {list(templates.keys())}"
        )
    
    template = templates[template_name]
    request = SyntheticRequest(
        name=f"Synthetic: {template_name}",
        description=f"Generated from template: {template_name}",
        category="Synthetic/Templates",
        method=template["method"],
        params=template["params"]
    )
    
    return await generate_synthetic_dataset(request, db, current_user)
