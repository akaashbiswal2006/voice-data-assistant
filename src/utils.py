"""Utility functions for the Voice Data Assistant"""
import pandas as pd
import streamlit as st
from pathlib import Path
from typing import Optional, List, Dict, Any
import hashlib
import json


def load_data(file_path: Path) -> Optional[pd.DataFrame]:
    """Load data from various file formats"""
    try:
        suffix = file_path.suffix.lower()
        if suffix == ".csv":
            return pd.read_csv(file_path)
        elif suffix in [".xlsx", ".xls"]:
            return pd.read_excel(file_path)
        elif suffix == ".json":
            return pd.read_json(file_path)
        else:
            st.error(f"Unsupported format: {suffix}")
            return None
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None


def get_data_info(df: pd.DataFrame) -> Dict[str, Any]:
    """Get comprehensive data information"""
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "memory_usage": df.memory_usage(deep=True).sum(),
        "missing_values": df.isnull().sum().to_dict(),
        "numeric_columns": list(df.select_dtypes(include=['number']).columns),
        "categorical_columns": list(df.select_dtypes(include=['object']).columns),
        "date_columns": list(df.select_dtypes(include=['datetime']).columns),
    }


def format_number(num: float) -> str:
    """Format numbers for display"""
    if abs(num) >= 1_000_000:
        return f"{num/1_000_000:.2f}M"
    elif abs(num) >= 1_000:
        return f"{num/1_000:.2f}K"
    return f"{num:,.2f}"


def generate_color_palette(n: int) -> List[str]:
    """Generate accessible color palette"""
    colors = [
        "#2E86AB", "#A23B72", "#F18F01", "#C73E1D",
        "#009688", "#673AB7", "#FF5722", "#795548",
        "#607D8B", "#3F51B5", "#E91E63", "#4CAF50"
    ]
    return (colors * (n // len(colors) + 1))[:n]


def safe_column_name(df: pd.DataFrame, name: str) -> Optional[str]:
    """Find column case-insensitively"""
    for col in df.columns:
        if col.lower() == name.lower():
            return col
    return None


def get_file_hash(file_path: Path) -> str:
    """Generate hash for file caching"""
    with open(file_path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


@st.cache_data
def load_sample_data() -> pd.DataFrame:
    """Load built-in sample dataset"""
    import numpy as np
    np.random.seed(42)
    n = 500
    return pd.DataFrame({
        "Date": pd.date_range("2024-01-01", periods=n, freq="D"),
        "Product": np.random.choice(["Widget A", "Widget B", "Widget C", "Widget D", "Widget E"], n),
        "Category": np.random.choice(["Electronics", "Home", "Office", "Sports"], n),
        "Region": np.random.choice(["North", "South", "East", "West", "Central"], n),
        "Sales": np.random.randint(100, 10000, n),
        "Quantity": np.random.randint(1, 100, n),
        "Price": np.round(np.random.uniform(10, 500, n), 2),
        "Customer_Type": np.random.choice(["New", "Returning", "VIP"], n, p=[0.3, 0.5, 0.2]),
        "Rating": np.round(np.random.uniform(1, 5, n), 1),
    })