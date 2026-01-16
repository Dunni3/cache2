"""
Collect CNN_VS docking scores from all active learning batches and save to a single CSV.

This script loads pre-extracted scores from batch{N}.npz files and combines them
into a pandas DataFrame for downstream analysis and visualization.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Collect CNN_VS scores from all batch .npz files into a single CSV"
    )
    p.add_argument(
        '--input_dir',
        type=str,
        default=None,
        help='Directory containing batch{N}.npz files. Defaults to features_and_labels/'
    )
    p.add_argument(
        '--output_file',
        type=str,
        default=None,
        help='Output CSV file path. Defaults to input_dir/all_batches_scores.csv'
    )
    p.add_argument(
        '--num_batches',
        type=int,
        default=6,
        help='Number of batches to load (0 to num_batches-1). Default: 6'
    )
    return p.parse_args()


def collect_scores(input_dir: Path, num_batches: int) -> pd.DataFrame:
    """
    Load CNN_VS scores and binding efficiency from each batch{N}.npz file and combine into a DataFrame.
    
    Parameters
    ----------
    input_dir : Path
        Directory containing batch{N}.npz files
    num_batches : int
        Number of batches to load (0 to num_batches-1)
    
    Returns
    -------
    pd.DataFrame
        DataFrame with columns ['cnn_vs', 'binding_efficiency', 'mw', 'batch']
        
    Notes
    -----
    The .npz files contain:
    - cnn_vs: raw CNN_VS docking scores
    - labels: binding efficiency = 100 * CNN_VS / molecular_weight
    
    Molecular weight is back-calculated as: mw = 100 * cnn_vs / labels
    """
    batch_dfs = []
    
    for batch_idx in range(num_batches):
        npz_file = input_dir / f"batch{batch_idx}.npz"
        
        if not npz_file.exists():
            print(f"Warning: {npz_file} not found, skipping batch {batch_idx}")
            continue
        
        print(f"Loading batch {batch_idx} from {npz_file}...")
        data = np.load(npz_file)
        
        # Extract CNN_VS scores and binding efficiency (labels)
        cnn_vs = data['cnn_vs']
        binding_efficiency = data['labels']  # This is 100 * CNN_VS / MW
        
        # Back-calculate molecular weight: MW = 100 * CNN_VS / binding_efficiency
        # Handle division by zero (though unlikely in practice)
        with np.errstate(divide='ignore', invalid='ignore'):
            mw = 100 * cnn_vs / binding_efficiency
            mw = np.where(np.isfinite(mw), mw, np.nan)
        
        # Create DataFrame for this batch
        batch_df = pd.DataFrame({
            'cnn_vs': cnn_vs,
            'binding_efficiency': binding_efficiency,
            'mw': mw,
            'batch': batch_idx
        })
        
        batch_dfs.append(batch_df)
        print(f"  -> {len(cnn_vs):,} molecules loaded")
    
    # Combine all batches
    combined_df = pd.concat(batch_dfs, ignore_index=True)
    print(f"\nTotal: {len(combined_df):,} molecules across {len(batch_dfs)} batches")
    
    return combined_df


def main():
    args = parse_args()
    
    # Set default input directory
    if args.input_dir is None:
        script_dir = Path(__file__).parent
        input_dir = script_dir.parent / "features_and_labels"
    else:
        input_dir = Path(args.input_dir)
    
    # Set default output file
    if args.output_file is None:
        output_file = input_dir / "all_batches_scores.csv"
    else:
        output_file = Path(args.output_file)
    
    # Collect scores from all batches
    df = collect_scores(input_dir, args.num_batches)
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    print(f"\nSaved to {output_file}")
    
    # Print summary statistics
    print("\n--- Summary Statistics by Batch (CNN_VS) ---")
    summary_cnnvs = df.groupby('batch')['cnn_vs'].agg(['count', 'mean', 'std', 'min', 'median', 'max'])
    summary_cnnvs.columns = ['Count', 'Mean', 'Std', 'Min', 'Median', 'Max']
    print(summary_cnnvs.to_string())
    
    print("\n--- Summary Statistics by Batch (Binding Efficiency = 100*CNN_VS/MW) ---")
    summary_be = df.groupby('batch')['binding_efficiency'].agg(['mean', 'std', 'min', 'median', 'max'])
    summary_be.columns = ['Mean', 'Std', 'Min', 'Median', 'Max']
    print(summary_be.to_string())


if __name__ == "__main__":
    main()
