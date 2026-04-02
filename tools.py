import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import io
import contextlib
import traceback
import os
from langchain.tools import tool

def get_csv_tools(df: pd.DataFrame, filename: str):
    """Factory to create tools bound to the current DataFrame."""
    
    # Shared namespace for run_python_code
    shared_namespace = {
        'df': df,
        'pd': pd,
        'np': np,
        'plt': plt,
        'filename': filename
    }

    @tool
    def get_dataframe_info(query: str = "") -> str:
        """Returns the shape, column names, dtypes, missing values, top 5 rows, and basic statistics of the DataFrame."""
        if df is None or df.empty:
            return "Error: DataFrame is empty or unreadable."
        
        info = []
        info.append(f"FileName: {filename}")
        info.append(f"Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        info.append("Columns and Data Types:")
        for col, dtype in df.dtypes.items():
            info.append(f"  - {col}: {dtype}")
        
        info.append("\nMissing Values:")
        missing = df.isnull().sum()
        for col, count in missing.items():
            if count > 0:
                info.append(f"  - {col}: {count}")
        if missing.sum() == 0:
            info.append("  None")
            
        info.append("\nFirst 5 rows:")
        info.append(df.head(5).to_string())
        
        info.append("\nSummary Statistics:")
        info.append(df.describe(include='all').to_string())
        
        return "\n".join(info)

    @tool
    def run_python_code(code: str) -> str:
        """Executes python code (pandas/matplotlib) to analyze the DataFrame `df`. 
        Returns stdout output. Code must use `df` as the dataframe pre-loaded in the environment.
        Print the result if you want to observe it.
        """
        # Strip markdown fences if present
        if code.startswith("```"):
            lines = code.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            code = "\n".join(lines)
            if code.startswith("python"):
                code = code[6:].strip()
            
        # Security: block dangerous imports
        dangerous = ['os', 'sys', 'subprocess', 'socket', 'shutil']
        for d in dangerous:
            if f'import {d}' in code or f'from {d}' in code:
                return f"Error: Importing '{d}' is not allowed for security reasons."

        output_buffer = io.StringIO()
        try:
            with contextlib.redirect_stdout(output_buffer):
                exec(code, shared_namespace)
            output = output_buffer.getvalue()
            if not output.strip():
                return "Code executed successfully but produced no print output. Did you forget to print() the result?"
            # Truncate to stay within context window limits
            if len(output) > 4000:
                output = output[:4000] + "\n... (output truncated)"
            return output
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
            return f"Error executing code:\n{error_msg}\nRemember to correct the code and try again."

    @tool
    def save_chart(chart_filename: str) -> str:
        """Saves the current matplotlib figure to the outputs directory. 
        Provide the filename, e.g., 'sales_trend.png'.
        Always call this after creating a matplotlib chart.
        """
        if not chart_filename.endswith(".png"):
            chart_filename += ".png"
            
        os.makedirs("outputs", exist_ok=True)
        filepath = os.path.join("outputs", chart_filename)
        
        try:
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            plt.close() # Cleanup
            return f"Chart successfully saved to {filepath}"
        except Exception as e:
            return f"Error saving chart: {str(e)}"

    @tool
    def list_column_values(column_name: str) -> str:
        """Returns value counts for a specific column in the DataFrame."""
        if column_name not in df.columns:
            # Fuzzy match suggestions
            lower_cols = {c.lower(): c for c in df.columns}
            matches = [c for lc, c in lower_cols.items() if column_name.lower() in lc]
            if matches:
                return f"Error: Column '{column_name}' not found. Did you mean: {', '.join(matches)}?"
            return f"Error: Column '{column_name}' not found in DataFrame."
            
        counts = df[column_name].value_counts()
        if len(counts) <= 30:
            return counts.to_string()
        else:
            return f"Showing top 10 values out of {len(counts)} unique values:\n" + counts.head(10).to_string()

    return [get_dataframe_info, run_python_code, save_chart, list_column_values]
