import pandas as pd
import numpy as np
from typing import Optional, Dict, Any, List, Tuple
from src.nlp_engine import ParsedCommand, Intent
from src.utils import format_number


class DataAnalyzer:
    """Perform data operations based on parsed commands"""

    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.original_df: Optional[pd.DataFrame] = None
        self.history: List[Dict] = []

    def load_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Load new dataset"""
        self.df = df.copy()
        self.original_df = df.copy()
        self.history = []
        return {
            "success": True,
            "message": f"Loaded {len(df):,} rows × {len(df.columns)} columns",
            "data_info": self._get_data_summary()
        }

    def execute(self, command: ParsedCommand) -> Dict[str, Any]:
        """Execute parsed command"""
        if self.df is None:
            return {"success": False, "message": "No data loaded. Please load a dataset first."}

        # Route to appropriate handler
        handlers = {
            Intent.SHOW: self._show_data,
            Intent.COUNT: self._count_rows,
            Intent.AVERAGE: self._calculate_average,
            Intent.SUM: self._calculate_sum,
            Intent.MIN: self._calculate_min,
            Intent.MAX: self._calculate_max,
            Intent.FILTER: self._filter_data,
            Intent.GROUP: self._group_data,
            Intent.SORT: self._sort_data,
            Intent.CHART: self._create_chart,
            Intent.HELP: self._show_help,
            Intent.CLEAR: self._clear_data,
            Intent.EXPORT: self._export_data,
            Intent.LOAD: lambda params: {
                "success": False,
                "message": "Use the Sample Data button or upload a file to load data."
            },
        }

        handler = handlers.get(command.intent)
        if handler:
            return handler(command.parameters)

        return {"success": False, "message": "I didn't understand that command."}

    def _show_data(self, params: Dict) -> Dict:
        rows = params.get('rows', 10)
        return {
            "success": True,
            "type": "table",
            "data": self.df.head(rows),
            "message": f"Showing first {rows} rows"
        }

    def _count_rows(self, params: Dict) -> Dict:
        count = len(self.df)
        return {
            "success": True,
            "type": "metric",
            "data": {"count": count},
            "message": f"Dataset has {count:,} rows"
        }

    def _calculate_average(self, params: Dict) -> Dict:
        col = params.get('column')
        if not col or col not in self.df.columns:
            return {"success": False, "message": f"Column not found. Available: {', '.join(self.df.columns[:10])}"}

        if not pd.api.types.is_numeric_dtype(self.df[col]):
            return {"success": False, "message": f"Column '{col}' is not numeric"}

        avg = self.df[col].mean()
        return {
            "success": True,
            "type": "metric",
            "data": {"column": col, "average": avg},
            "message": f"Average of {col}: {format_number(avg)}"
        }

    def _calculate_sum(self, params: Dict) -> Dict:
        col = params.get('column')
        if not col or col not in self.df.columns:
            return {"success": False, "message": f"Column not found"}
        if not pd.api.types.is_numeric_dtype(self.df[col]):
            return {"success": False, "message": f"Column '{col}' is not numeric"}

        total = self.df[col].sum()
        return {
            "success": True,
            "type": "metric",
            "data": {"column": col, "sum": total},
            "message": f"Total of {col}: {format_number(total)}"
        }

    def _calculate_min(self, params: Dict) -> Dict:
        col = params.get('column')
        if not col or col not in self.df.columns:
            return {"success": False, "message": f"Column not found"}
        if not pd.api.types.is_numeric_dtype(self.df[col]):
            return {"success": False, "message": f"Column '{col}' is not numeric"}

        min_val = self.df[col].min()
        return {
            "success": True,
            "type": "metric",
            "data": {"column": col, "min": min_val},
            "message": f"Minimum of {col}: {format_number(min_val)}"
        }

    def _calculate_max(self, params: Dict) -> Dict:
        col = params.get('column')
        if not col or col not in self.df.columns:
            return {"success": False, "message": f"Column not found"}
        if not pd.api.types.is_numeric_dtype(self.df[col]):
            return {"success": False, "message": f"Column '{col}' is not numeric"}

        max_val = self.df[col].max()
        return {
            "success": True,
            "type": "metric",
            "data": {"column": col, "max": max_val},
            "message": f"Maximum of {col}: {format_number(max_val)}"
        }

    def _filter_data(self, params: Dict) -> Dict:
        col = params.get('column')
        op = params.get('operator')
        val = params.get('value')

        if not col or col not in self.df.columns:
            return {"success": False, "message": f"Column '{col}' not found"}

        try:
            if op in ['>', 'gt']:
                self.df = self.df[self.df[col] > val]
            elif op in ['<', 'lt']:
                self.df = self.df[self.df[col] < val]
            elif op in ['>=', 'gte']:
                self.df = self.df[self.df[col] >= val]
            elif op in ['<=', 'lte']:
                self.df = self.df[self.df[col] <= val]
            elif op in ['==', '=']:
                self.df = self.df[self.df[col] == val]
            else:
                return {"success": False, "message": f"Unsupported operator: {op}"}

            self.history.append({"action": "filter", "column": col, "operator": op, "value": val})

            return {
                "success": True,
                "type": "info",
                "data": {"rows_remaining": len(self.df)},
                "message": f"Filtered to {len(self.df):,} rows where {col} {op} {val}"
            }
        except Exception as e:
            return {"success": False, "message": f"Filter error: {str(e)}"}

    def _group_data(self, params: Dict) -> Dict:
        col = params.get('column')
        if not col or col not in self.df.columns:
            return {"success": False, "message": f"Column '{col}' not found"}

        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) == 0:
            return {"success": False, "message": "No numeric columns to aggregate"}

        grouped = self.df.groupby(col)[numeric_cols].agg(['mean', 'sum', 'count']).round(2)

        return {
            "success": True,
            "type": "table",
            "data": grouped,
            "message": f"Grouped by {col}"
        }

    def _sort_data(self, params: Dict) -> Dict:
        col = params.get('column')
        ascending = params.get('ascending', True)

        if not col or col not in self.df.columns:
            return {"success": False, "message": f"Column '{col}' not found"}

        self.df = self.df.sort_values(by=col, ascending=ascending)
        self.history.append({"action": "sort", "column": col, "ascending": ascending})

        return {
            "success": True,
            "type": "info",
            "data": {},
            "message": f"Sorted by {col} ({'ascending' if ascending else 'descending'})"
        }

    def _create_chart(self, params: Dict) -> Dict:
        col = params.get('column')
        chart_type = params.get('chart_type', 'bar')

        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = self.df.select_dtypes(include=['object']).columns.tolist()

        if not col:
            if numeric_cols:
                col = numeric_cols[0]
            else:
                return {"success": False, "message": "No numeric columns for chart"}

        if col not in self.df.columns:
            return {"success": False, "message": f"Column '{col}' not found"}

        chart_data = self._prepare_chart_data(col, chart_type, numeric_cols, cat_cols)

        return {
            "success": True,
            "type": "chart",
            "data": chart_data,
            "chart_type": chart_type,
            "column": col,
            "message": f"Created {chart_type} chart for {col}"
        }

    def _prepare_chart_data(self, col: str, chart_type: str,
                            numeric_cols: List, cat_cols: List) -> Dict:
        """Prepare data for charting"""
        if chart_type == 'pie' and cat_cols:
            # Pie chart: value counts of categorical
            target_col = cat_cols[0] if col not in cat_cols else col
            counts = self.df[target_col].value_counts().head(10)
            return {
                "labels": counts.index.tolist(),
                "values": counts.values.tolist(),
                "title": f"Distribution of {target_col}"
            }
        elif chart_type in ['bar', 'line']:
            if col in cat_cols:
                # Categorical: show count or average of first numeric
                if numeric_cols:
                    agg_data = self.df.groupby(col)[numeric_cols[0]].mean().sort_values(ascending=False).head(15)
                    return {
                        "x": agg_data.index.tolist(),
                        "y": agg_data.values.tolist(),
                        "title": f"Average {numeric_cols[0]} by {col}",
                        "x_label": col,
                        "y_label": f"Avg {numeric_cols[0]}"
                    }
                else:
                    counts = self.df[col].value_counts().head(15)
                    return {
                        "x": counts.index.tolist(),
                        "y": counts.values.tolist(),
                        "title": f"Count by {col}",
                        "x_label": col,
                        "y_label": "Count"
                    }
            else:
                # Numeric column
                if chart_type == 'line' and 'date' in str(self.df[col].dtype).lower():
                    # Time series
                    sorted_df = self.df.sort_values(col)
                    return {
                        "x": sorted_df[col].tolist(),
                        "y": sorted_df[numeric_cols[0]].tolist() if numeric_cols else [],
                        "title": f"{numeric_cols[0]} over {col}" if numeric_cols else f"Values over {col}",
                        "x_label": col,
                        "y_label": numeric_cols[0] if numeric_cols else "Value"
                    }
                else:
                    # Histogram for numeric
                    hist, bins = np.histogram(self.df[col].dropna(), bins=20)
                    return {
                        "x": [(bins[i] + bins[i + 1]) / 2 for i in range(len(hist))],
                        "y": hist.tolist(),
                        "title": f"Distribution of {col}",
                        "x_label": col,
                        "y_label": "Frequency"
                    }
        elif chart_type == 'scatter' and len(numeric_cols) >= 2:
            x_col = numeric_cols[0]
            y_col = numeric_cols[1] if col not in numeric_cols else col
            return {
                "x": self.df[x_col].tolist(),
                "y": self.df[y_col].tolist(),
                "title": f"{y_col} vs {x_col}",
                "x_label": x_col,
                "y_label": y_col
            }

        # Default
        return {"x": [], "y": [], "title": "Chart"}

    def _show_help(self, params: Dict) -> Dict:
        return {
            "success": True,
            "type": "help",
            "data": self._get_help_text(),
            "message": "Here are the available commands:"
        }

    def _get_help_text(self) -> Dict:
        return {
            "Data Loading": [
                '"Load sales data" - Load a dataset',
                '"Open sample data" - Use built-in sample',
            ],
            "Data Exploration": [
                '"Show me the data" - View first 10 rows',
                '"Show 20 rows" - View specific number',
                '"How many rows?" - Count total rows',
            ],
            "Statistics": [
                '"Average of sales" - Calculate mean',
                '"Total of revenue" - Calculate sum',
                '"Minimum of price" - Find minimum',
                '"Maximum of quantity" - Find maximum',
            ],
            "Filtering & Sorting": [
                '"Filter where sales > 1000" - Filter rows',
                '"Group by region" - Group and aggregate',
                '"Sort by date descending" - Sort data',
            ],
            "Visualization": [
                '"Make a bar chart" - Bar chart',
                '"Show pie chart of category" - Pie chart',
                '"Create line chart of sales" - Line chart',
                '"Scatter plot of price vs quantity" - Scatter',
            ],
            "Other": [
                '"Clear" - Reset to original data',
                '"Export as csv" - Download current data',
                '"Help" - Show this help',
            ]
        }

    def _clear_data(self, params: Dict) -> Dict:
        if self.original_df is not None:
            self.df = self.original_df.copy()
            self.history = []
            return {"success": True, "message": "Data reset to original"}
        return {"success": False, "message": "No original data to reset to"}

    def _export_data(self, params: Dict) -> Dict:
        fmt = params.get('format', 'csv')
        return {
            "success": True,
            "type": "export",
            "data": {"format": fmt, "df": self.df},
            "message": f"Ready to export as {fmt.upper()}"
        }

    def _get_data_summary(self) -> Dict:
        if self.df is None:
            return {}
        return {
            "rows": len(self.df),
            "columns": len(self.df.columns),
            "column_names": list(self.df.columns),
            "dtypes": self.df.dtypes.astype(str).to_dict(),
        }

    def get_current_data(self) -> Optional[pd.DataFrame]:
        return self.df

    def get_original_data(self) -> Optional[pd.DataFrame]:
        return self.original_df


# Global instance
_data_analyzer = None


def get_data_analyzer() -> DataAnalyzer:
    global _data_analyzer
    if _data_analyzer is None:
        _data_analyzer = DataAnalyzer()
    return _data_analyzer