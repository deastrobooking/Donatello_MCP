
"""
Synthetic dataset generation using various methods
"""
from typing import Dict, List, Optional, Literal
import pandas as pd
import numpy as np
from pathlib import Path
import json

class SyntheticGenerator:
    """Generate synthetic datasets using various methods"""
    
    def __init__(self):
        """Initialize synthetic generator"""
        self.methods = {
            'copula': self._generate_copula,
            'ctgan': self._generate_ctgan,
            'sklearn': self._generate_sklearn,
            'timeseries': self._generate_timeseries,
            'faker': self._generate_faker
        }
    
    async def generate(
        self,
        method: Literal['copula', 'ctgan', 'sklearn', 'timeseries', 'faker'],
        params: Dict,
        output_path: Optional[str] = None
    ) -> Dict:
        """
        Generate synthetic dataset
        
        Args:
            method: Generation method to use
            params: Method-specific parameters
            output_path: Where to save the dataset
            
        Returns:
            Generation result with stats and paths
        """
        if method not in self.methods:
            raise ValueError(f"Unknown method: {method}. Available: {list(self.methods.keys())}")
        
        df = await self.methods[method](params)
        
        result = {
            "method": method,
            "rows": len(df),
            "columns": list(df.columns),
            "stats": self._compute_stats(df)
        }
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save as both parquet and jsonl
            parquet_path = output_path.with_suffix('.parquet')
            jsonl_path = output_path.with_suffix('.jsonl')
            
            df.to_parquet(parquet_path, index=False)
            df.to_json(jsonl_path, orient='records', lines=True)
            
            result["parquet_path"] = str(parquet_path)
            result["jsonl_path"] = str(jsonl_path)
        
        return result
    
    async def _generate_copula(self, params: Dict) -> pd.DataFrame:
        """Generate using Gaussian Copula (requires SDV)"""
        try:
            from sdv.single_table import GaussianCopulaSynthesizer
            from sdv.metadata import SingleTableMetadata
        except ImportError:
            return self._fallback_gaussian(params)
        
        # If source data provided, learn from it
        if "source_data" in params:
            source_df = pd.read_csv(params["source_data"])
            metadata = SingleTableMetadata()
            metadata.detect_from_dataframe(source_df)
            
            synth = GaussianCopulaSynthesizer(
                metadata,
                enforce_min_max_values=params.get("enforce_min_max", True)
            )
            synth.fit(source_df)
            
            num_rows = params.get("num_rows", len(source_df))
            return synth.sample(num_rows=num_rows)
        else:
            # Use fallback for schema-only generation
            return self._fallback_gaussian(params)
    
    async def _generate_ctgan(self, params: Dict) -> pd.DataFrame:
        """Generate using CTGAN (requires SDV)"""
        try:
            from sdv.single_table import CTGANSynthesizer
            from sdv.metadata import SingleTableMetadata
        except ImportError:
            return self._fallback_gaussian(params)
        
        if "source_data" not in params:
            return self._fallback_gaussian(params)
        
        source_df = pd.read_csv(params["source_data"])
        metadata = SingleTableMetadata()
        metadata.detect_from_dataframe(source_df)
        
        synth = CTGANSynthesizer(
            metadata,
            epochs=params.get("epochs", 300),
            verbose=params.get("verbose", False)
        )
        synth.fit(source_df)
        
        num_rows = params.get("num_rows", len(source_df))
        return synth.sample(num_rows=num_rows)
    
    async def _generate_sklearn(self, params: Dict) -> pd.DataFrame:
        """Generate using sklearn make_* functions"""
        from sklearn.datasets import (
            make_classification, make_regression, 
            make_blobs, make_moons
        )
        
        dataset_type = params.get("type", "classification")
        n_samples = params.get("num_rows", 1000)
        n_features = params.get("n_features", 10)
        
        if dataset_type == "classification":
            X, y = make_classification(
                n_samples=n_samples,
                n_features=n_features,
                n_informative=params.get("n_informative", n_features // 2),
                n_redundant=params.get("n_redundant", n_features // 4),
                n_classes=params.get("n_classes", 2),
                random_state=params.get("random_state", 42)
            )
            df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(n_features)])
            df["target"] = y
            
        elif dataset_type == "regression":
            X, y = make_regression(
                n_samples=n_samples,
                n_features=n_features,
                noise=params.get("noise", 10.0),
                random_state=params.get("random_state", 42)
            )
            df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(n_features)])
            df["target"] = y
            
        elif dataset_type == "blobs":
            X, y = make_blobs(
                n_samples=n_samples,
                n_features=n_features,
                centers=params.get("centers", 3),
                random_state=params.get("random_state", 42)
            )
            df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(n_features)])
            df["cluster"] = y
            
        elif dataset_type == "moons":
            X, y = make_moons(
                n_samples=n_samples,
                noise=params.get("noise", 0.1),
                random_state=params.get("random_state", 42)
            )
            df = pd.DataFrame(X, columns=["feature_0", "feature_1"])
            df["target"] = y
        
        else:
            raise ValueError(f"Unknown sklearn type: {dataset_type}")
        
        return df
    
    async def _generate_timeseries(self, params: Dict) -> pd.DataFrame:
        """Generate time series data using ARIMA or simple patterns"""
        try:
            from statsmodels.tsa.arima.model import ARIMA
            use_arima = True
        except ImportError:
            use_arima = False
        
        n_periods = params.get("num_rows", 1000)
        freq = params.get("freq", "H")
        
        # Generate date range
        dates = pd.date_range(
            start=params.get("start_date", "2024-01-01"),
            periods=n_periods,
            freq=freq
        )
        
        if use_arima and "source_data" in params:
            # Learn from source
            source_df = pd.read_csv(params["source_data"], parse_dates=[0])
            source_values = source_df.iloc[:, 1].values
            
            model = ARIMA(source_values, order=params.get("order", (2, 0, 2)))
            fitted = model.fit()
            simulated = fitted.simulate(nsimulations=n_periods)
            
            df = pd.DataFrame({
                "timestamp": dates,
                "value": simulated
            })
        else:
            # Generate synthetic pattern
            t = np.arange(n_periods)
            
            # Trend + seasonality + noise
            trend = params.get("trend", 0.1) * t
            seasonality = params.get("amplitude", 10) * np.sin(
                2 * np.pi * t / params.get("period", 24)
            )
            noise = np.random.normal(0, params.get("noise", 1), n_periods)
            
            values = trend + seasonality + noise + params.get("baseline", 100)
            
            df = pd.DataFrame({
                "timestamp": dates,
                "value": values
            })
        
        return df
    
    async def _generate_faker(self, params: Dict) -> pd.DataFrame:
        """Generate realistic fake data using Faker"""
        try:
            from faker import Faker
        except ImportError:
            # Fallback to simple random data
            return self._fallback_faker(params)
        
        fake = Faker()
        n_samples = params.get("num_rows", 1000)
        schema = params.get("schema", {
            "name": "name",
            "email": "email",
            "address": "address",
            "company": "company"
        })
        
        data = {}
        for col_name, faker_method in schema.items():
            if hasattr(fake, faker_method):
                generator = getattr(fake, faker_method)
                data[col_name] = [generator() for _ in range(n_samples)]
            else:
                # Custom types
                if faker_method == "random_int":
                    low = params.get(f"{col_name}_min", 0)
                    high = params.get(f"{col_name}_max", 100)
                    data[col_name] = np.random.randint(low, high, n_samples)
                elif faker_method == "random_float":
                    low = params.get(f"{col_name}_min", 0.0)
                    high = params.get(f"{col_name}_max", 100.0)
                    data[col_name] = np.random.uniform(low, high, n_samples)
                else:
                    data[col_name] = [None] * n_samples
        
        return pd.DataFrame(data)
    
    def _fallback_gaussian(self, params: Dict) -> pd.DataFrame:
        """Fallback Gaussian generation when SDV not available"""
        n_samples = params.get("num_rows", 1000)
        n_features = params.get("n_features", 5)
        
        # Generate correlated features
        mean = np.zeros(n_features)
        cov = np.eye(n_features) * 0.5 + 0.5  # Some correlation
        
        X = np.random.multivariate_normal(mean, cov, size=n_samples)
        df = pd.DataFrame(X, columns=[f"feature_{i}" for i in range(n_features)])
        
        return df
    
    def _fallback_faker(self, params: Dict) -> pd.DataFrame:
        """Fallback faker when library not available"""
        n_samples = params.get("num_rows", 1000)
        
        data = {
            "id": range(n_samples),
            "value": np.random.randn(n_samples),
            "category": np.random.choice(["A", "B", "C"], n_samples)
        }
        
        return pd.DataFrame(data)
    
    def _compute_stats(self, df: pd.DataFrame) -> Dict:
        """Compute basic statistics"""
        stats = {
            "shape": df.shape,
            "dtypes": df.dtypes.astype(str).to_dict(),
            "missing": df.isnull().sum().to_dict(),
        }
        
        # Numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            stats["numeric_summary"] = df[numeric_cols].describe().to_dict()
        
        return stats
