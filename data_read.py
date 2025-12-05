import zipfile
import pandas as pd
import io
from pathlib import Path

def analyze_zip_csvs(zip_file_path, analyze_first_only=True):
    """
    Read a ZIP file containing CSV files, analyze only the first one in detail,
    but store all datasets for further use.
    """
    datasets = {}
    analysis_results = {}
    
    try:
        with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
            # List all files in the ZIP
            file_list = zip_ref.namelist()
            csv_files = [f for f in file_list if f.lower().endswith('.csv')]
            
            print(f"Found {len(csv_files)} CSV files in the ZIP archive:")
            for i, csv_file in enumerate(csv_files):
                print(f"  {i+1}. {csv_file}")
            
            # Read all CSV files
            for i, csv_file in enumerate(csv_files):
                print(f"\n{'='*60}")
                
                try:
                    # Read CSV file from ZIP
                    with zip_ref.open(csv_file) as file:
                        # Try reading with different encodings if needed
                        try:
                            df = pd.read_csv(file)
                        except UnicodeDecodeError:
                            file.seek(0)  # Reset file pointer
                            df = pd.read_csv(file, encoding='latin-1')
                    
                    # Store the dataset
                    dataset_name = Path(csv_file).stem  # Remove .csv extension
                    datasets[dataset_name] = df
                    
                    # Analyze only the first CSV file in detail
                    if i == 0 and analyze_first_only:
                        print(f"DETAILED ANALYSIS: {csv_file}")
                        print(f"{'='*60}")
                        analysis = analyze_dataframe(df, dataset_name)
                        analysis_results[dataset_name] = analysis
                    else:
                        print(f"STORED (No detailed analysis): {csv_file}")
                        print(f"Shape: {df.shape} ({df.shape[0]} rows, {df.shape[1]} columns)")
                        print(f"Columns: {list(df.columns)}")
                        # Store basic info without detailed analysis
                        analysis_results[dataset_name] = {
                            'name': dataset_name,
                            'shape': df.shape,
                            'columns': list(df.columns),
                            'stored_only': True
                        }
                    
                except Exception as e:
                    print(f"Error reading {csv_file}: {e}")
                    continue
                    
    except FileNotFoundError:
        print(f"ZIP file not found: {zip_file_path}")
        return None, None
    except zipfile.BadZipFile:
        print(f"Invalid ZIP file: {zip_file_path}")
        return None, None
    
    return datasets, analysis_results

def analyze_dataframe(df, name):
    """
    Analyze a DataFrame and return basic information
    """
    analysis = {
        'name': name,
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'null_counts': df.isnull().sum().to_dict(),
        'basic_stats': {},
        'sample_data': df.head(3)
    }
    
    # Basic statistics for numeric columns
    numeric_cols = df.select_dtypes(include=['number']).columns
    if not numeric_cols.empty:
        analysis['basic_stats'] = df[numeric_cols].describe().to_dict()
    
    # Print detailed analysis
    print(f"Dataset: {name}")
    print(f"Shape: {df.shape} ({df.shape[0]} rows, {df.shape[1]} columns)")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    print(f"\nCOLUMN DETAILS:")
    for col in df.columns:
        dtype = df[col].dtype
        null_count = df[col].isnull().sum()
        null_percent = (null_count / len(df)) * 100
        unique_count = df[col].nunique()
        
        print(f"  - {col} ({dtype})")
        print(f"      Nulls: {null_count} ({null_percent:.1f}%)")
        print(f"      Unique values: {unique_count}")
        
        # Additional info based on data type
        if pd.api.types.is_numeric_dtype(df[col]):
            print(f"      Range: {df[col].min():.2f} to {df[col].max():.2f}")
            print(f"      Mean: {df[col].mean():.2f}, Std: {df[col].std():.2f}")
        elif pd.api.types.is_string_dtype(df[col]):
            sample_values = df[col].dropna().head(3).tolist()
            print(f"      Sample: {sample_values}")
            most_frequent = df[col].mode()
            if not most_frequent.empty:
                print(f"      Most frequent: '{most_frequent.iloc[0]}' ({(df[col] == most_frequent.iloc[0]).sum()} occurrences)")
    
    print(f"\nFirst 3 rows:")
    print(df.head(3))
    
    # Data quality summary
    total_cells = df.shape[0] * df.shape[1]
    null_cells = df.isnull().sum().sum()
    print(f"\nDATA QUALITY SUMMARY:")
    print(f"  Complete cells: {(total_cells - null_cells)/total_cells*100:.1f}%")
    print(f"  Null cells: {null_cells/total_cells*100:.1f}%")
    print(f"  Duplicate rows: {df.duplicated().sum()} ({df.duplicated().sum()/len(df)*100:.1f}%)")
    
    print(f"{'='*60}")
    
    return analysis

# Usage example
if __name__ == "__main__":
    zip_path = "C:/Users/2004s/Game_theory_project/Game_theory_project/archive.zip"  # Replace with your ZIP file path
    
    print("Loading ZIP file...")
    datasets, analysis = analyze_zip_csvs(zip_path, analyze_first_only=True)
    
    if datasets:
        print(f"\n{'#'*80}")
        print("SUMMARY - ALL DATASETS")
        print(f"{'#'*80}")
        for name, df in datasets.items():
            analysis_info = analysis.get(name, {})
            if analysis_info.get('stored_only'):
                print(f"📁 {name}: {df.shape[0]} rows × {df.shape[1]} columns (Stored only)")
            else:
                print(f"🔍 {name}: {df.shape[0]} rows × {df.shape[1]} columns (Detailed analysis)")
        
        print(f"\nYou can access individual datasets like this:")
        print(f"  datasets['{list(datasets.keys())[0]}']  # First dataset")
        if len(datasets) > 1:
            print(f"  datasets['{list(datasets.keys())[1]}']  # Second dataset")
        
        # Example: Show what you can do with the stored datasets
        print(f"\nExample - Basic info for all stored datasets:")
        for name, df in datasets.items():
            print(f"  {name}: {len(df)} rows, {len(df.columns)} columns")