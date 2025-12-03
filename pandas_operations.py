"""Pandas-based data operations for DataFlow Engine.

This is a Pandas alternative to the Polars version.
Use this when Polars isn't available.

All operations return new DataFrameOps instances for chaining.
"""

import pandas as pd
from typing import List, Optional, Dict, Any
from pathlib import Path
import re


class DataFrameOps:
    """Chainable wrapper around Pandas DataFrame for fluent API."""

    def __init__(self, df: pd.DataFrame):
        """Initialize with a Pandas DataFrame.

        Args:
            df: Pandas DataFrame to operate on
        """
        self.df = df

    def filter(self, condition: str) -> "DataFrameOps":
        """Filter rows based on a condition.

        Args:
            condition: Condition string (e.g., "age > 25", "dept == 'Sales'")

        Returns:
            New DataFrameOps instance with filtered data
        """
        try:
            # Parse the condition string
            # Format: `column` operator value
            # Remove backticks and parse
            condition = condition.replace("`", "")
            
            # Match pattern: column operator value
            pattern = r'([\w]+)\s*(>|<|==|!=|>=|<=)\s*(.+)'
            match = re.match(pattern, condition.strip())
            
            if not match:
                raise ValueError(f"Invalid filter format: {condition}")
            
            col, op, val = match.groups()
            col = col.strip()
            op = op.strip()
            val = val.strip()
            
            # Remove quotes from string values
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            elif val.startswith("'") and val.endswith("'"):
                val = val[1:-1]
            
            # Try to convert to number
            try:
                val = float(val)
            except ValueError:
                pass  # Keep as string
            
            # Get the column
            if col not in self.df.columns:
                raise ValueError(f"Column '{col}' not found")
            
            column_data = self.df[col]
            
            # Apply the operator
            if op == '>':
                mask = column_data > val
            elif op == '<':
                mask = column_data < val
            elif op == '==':
                mask = column_data == val
            elif op == '!=':
                mask = column_data != val
            elif op == '>=':
                mask = column_data >= val
            elif op == '<=':
                mask = column_data <= val
            else:
                raise ValueError(f"Unknown operator: {op}")
            
            # Apply the mask
            filtered = self.df[mask].copy()
            return DataFrameOps(filtered)
        
        except Exception as e:
            raise ValueError(f"Filter failed: {str(e)}")

    def aggregate(self, group_by: Optional[List[str]] = None, **aggs) -> "DataFrameOps":
        """Aggregate data with GROUP BY and aggregation functions.

        Args:
            group_by: List of columns to group by
            **aggs: Aggregation functions (e.g., count='id', total='amount')

        Returns:
            New DataFrameOps instance with aggregated data
        """
        if group_by:
            # Convert agg dict to proper pandas format
            agg_dict = {}
            for col_name, col_ref in aggs.items():
                if isinstance(col_ref, str):
                    # Extract function and column from strings like "sum(amount)"
                    if '(' in col_ref and ')' in col_ref:
                        func = col_ref.split('(')[0]
                        col = col_ref.split('(')[1].split(')')[0]
                        if col not in agg_dict:
                            agg_dict[col] = []
                        agg_dict[col].append(func)
                    else:
                        # Simple column reference
                        if col_ref not in agg_dict:
                            agg_dict[col_ref] = []
                        agg_dict[col_ref].append('sum')
            
            # If agg_dict is empty, build it from kwargs
            if not agg_dict:
                # Handle simple aggregations
                result = self.df.groupby(group_by).size().reset_index(name='count')
                return DataFrameOps(result)
            
            result = self.df.groupby(group_by).agg(agg_dict).reset_index()
            result.columns = [col[0] if col[1] == '' else f"{col[1]}_{col[0]}" 
                             for col in result.columns]
        else:
            # Single aggregation without grouping
            result = pd.DataFrame({k: [v] for k, v in aggs.items()})
        
        return DataFrameOps(result)

    def pivot(
        self,
        pivot_column: str,
        values_column: str,
        aggregate_fn: str = "sum",
    ) -> "DataFrameOps":
        """Pivot data to transform rows into columns.

        Args:
            pivot_column: Column to pivot into new columns
            values_column: Column containing values to aggregate
            aggregate_fn: Aggregation function (sum, count, mean, etc.)

        Returns:
            New DataFrameOps instance with pivoted data
        """
        # Find the grouping columns (all except pivot_column and values_column)
        group_cols = [col for col in self.df.columns 
                     if col not in [pivot_column, values_column]]
        
        if group_cols:
            pivoted = self.df.pivot_table(
                index=group_cols,
                columns=pivot_column,
                values=values_column,
                aggfunc=aggregate_fn
            ).reset_index()
        else:
            pivoted = self.df.pivot_table(
                columns=pivot_column,
                values=values_column,
                aggfunc=aggregate_fn
            ).reset_index()
        
        return DataFrameOps(pivoted)

    def join(
        self,
        other: "DataFrameOps",
        on: List[str],
        how: str = "inner",
    ) -> "DataFrameOps":
        """Join with another DataFrameOps instance.

        Args:
            other: DataFrameOps instance to join with
            on: Column(s) to join on
            how: Join type (inner, left, right, outer)

        Returns:
            New DataFrameOps instance with joined data
        """
        joined = self.df.merge(other.df, on=on, how=how)
        return DataFrameOps(joined)

    def sort(
        self,
        columns: List[str],
        descending: bool = False,
    ) -> "DataFrameOps":
        """Sort by one or more columns.

        Args:
            columns: Columns to sort by
            descending: Sort in descending order

        Returns:
            New DataFrameOps instance with sorted data
        """
        sorted_df = self.df.sort_values(columns, ascending=not descending)
        return DataFrameOps(sorted_df.reset_index(drop=True))

    def limit(self, n: int) -> "DataFrameOps":
        """Limit to first n rows.

        Args:
            n: Number of rows to keep

        Returns:
            New DataFrameOps instance with limited rows
        """
        limited = self.df.head(n)
        return DataFrameOps(limited)

    def select(self, columns: List[str]) -> "DataFrameOps":
        """Select specific columns.

        Args:
            columns: Column names to select

        Returns:
            New DataFrameOps instance with selected columns
        """
        selected = self.df[columns]
        return DataFrameOps(selected)

    def rename(self, mapping: Dict[str, str]) -> "DataFrameOps":
        """Rename columns.

        Args:
            mapping: Dict of old_name -> new_name

        Returns:
            New DataFrameOps instance with renamed columns
        """
        renamed = self.df.rename(columns=mapping)
        return DataFrameOps(renamed)

    def drop_nulls(self, subset: Optional[List[str]] = None) -> "DataFrameOps":
        """Drop rows with null values.

        Args:
            subset: Columns to check for nulls (None = all columns)

        Returns:
            New DataFrameOps instance with nulls dropped
        """
        dropped = self.df.dropna(subset=subset)
        return DataFrameOps(dropped)

    def profile(self) -> Dict[str, Any]:
        """Generate data profile statistics.

        Returns:
            Dictionary with profile info (rows, cols, nulls, dtypes, etc.)
        """
        profile = {
            "rows": len(self.df),
            "columns": len(self.df.columns),
            "column_names": list(self.df.columns),
            "data_types": {col: str(dtype) for col, dtype in zip(self.df.columns, self.df.dtypes)},
            "memory_usage": self.df.memory_usage(deep=True).sum() / (1024 * 1024),  # MB
        }
        
        # Count nulls per column
        nulls = {}
        for col in self.df.columns:
            nulls[col] = self.df[col].isna().sum()
        profile["nulls_per_column"] = nulls
        
        return profile

    def show(self, rows: int = 10) -> None:
        """Pretty-print the DataFrame.

        Args:
            rows: Number of rows to display
        """
        print(self.df.head(rows).to_string())

    def to_dict(self) -> Dict[str, List[Any]]:
        """Convert to dictionary format."""
        return self.df.to_dict(orient='list')

    def to_list(self) -> List[Dict[str, Any]]:
        """Convert to list of dicts (row-oriented)."""
        return self.df.to_dict(orient='records')


def load_data(path: str) -> DataFrameOps:
    """Load data from various formats.

    Args:
        path: Path to data file (CSV, JSON, Parquet, Excel)

    Returns:
        DataFrameOps instance
    """
    path = Path(path)
    
    if path.suffix == ".csv":
        df = pd.read_csv(path)
    elif path.suffix == ".json":
        df = pd.read_json(path)
    elif path.suffix == ".parquet":
        try:
            df = pd.read_parquet(path)
        except ImportError:
            raise ImportError("Parquet support requires 'pyarrow' package")
    elif path.suffix in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}")
    
    return DataFrameOps(df)


def save_data(ops: DataFrameOps, path: str, format: str = "csv") -> None:
    """Save data to various formats.

    Args:
        ops: DataFrameOps instance
        path: Output file path
        format: Output format (csv, json, parquet, excel)
    """
    path = Path(path)
    
    if format == "csv":
        ops.df.to_csv(path, index=False)
    elif format == "json":
        ops.df.to_json(path, orient='records', indent=2)
    elif format == "parquet":
        try:
            ops.df.to_parquet(path, index=False)
        except ImportError:
            raise ImportError("Parquet support requires 'pyarrow' package")
    elif format == "excel":
        ops.df.to_excel(path, index=False)
    else:
        raise ValueError(f"Unsupported format: {format}")
