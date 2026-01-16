# CACHE Challenge 2: Computational Hit-Finding for SARS-CoV-2 Nsp13

**2nd Place Overall** in the Critical Assessment of Computational Hit-finding Experiments (CACHE) Challenge 2

## Overview

This repository contains the computational workflow for identifying small-molecule ligands targeting the RNA-binding site of the SARS-CoV-2 helicase **Nsp13**. Our approach achieved second place overall in the challenge, identifying multiple experimentally confirmed binders including the single strongest-binding compound measured across all participants.

## Reproducibility

This repository is not reproducible. It does not contain the Enamine REAL data as the starting point or intermediate processed versions, docked molecules, etc.. The code itself is also not necessarily reproducible as it is a hairball collection of python scripts and slurm scripts with many hard-coded paths. For now this repository is for the purposes of documentation and transparency in how the results are generated, not to be a reuseable pipeline or anything like that.

### Key Results
- **Round 1**: 14/67 compounds (21%) showed measurable binding affinity by SPR; 5 advanced to hit expansion
- **Round 2**: 8/44 compounds (18%) confirmed with dose-response binding (KD: 18-688 μM)
- **Best Hit**: CACHE_1456_42 with KD ~50 μM and highest expert committee score

## Methods

Our pipeline combines:
1. **Large-scale molecular docking** with [gnina](https://github.com/gnina/gnina) (GPU-accelerated CNN-scoring)
2. **Machine learning-accelerated active learning** using XGBoost surrogate models
3. **Similarity-based hit expansion** for Round 2 optimization

### Database
We screened the **Enamine REAL database** (~4.4 billion compounds after filtering):
- Heavy atom count: 14-38
- Molecular weight: ≤500 Da  
- LogP: ≤4
- PAINS-filtered

## Repository Structure

### Core Pipeline Scripts

#### `batch_selection/`
Scripts for iterative batch selection in the active learning loop:
- `parallel_search.py` - Search database chunks using surrogate model predictions
- `curate_batch.py` - Curate molecules for docking based on diversity/scores
- `gen_docking_cmds.py` - Generate gnina docking commands
- `make_conformers.py` - Generate 3D conformers from SMILES using RDKit
- `split_batch.py` - Split batches for parallel processing
- `generate_idset.py` - Generate ID sets of previously docked molecules

#### `enamine/`
Scripts for processing the Enamine REAL database:
- `split_enamine.py` - Split large database files into manageable chunks
- `process_splits.py` - Compute RDKit Morgan fingerprints for database chunks
- `fix_splits.py` - Validate and fix processed splits

#### `surrogate_models/`
Machine learning surrogate model development:
- `surrogate_model_scripts/train.py` - Train XGBoost models on docking scores
- `surrogate_model_scripts/get_features_labels.py` - Extract fingerprint features from docked molecules
- `surrogate_model_scripts/collect_batch_scores.py` - Aggregate scores across batches
- `surrogate_model_dev/cross_val_models.py` - Cross-validation for model selection
- `analysis/score_distribution_analysis.ipynb` - Analysis of score distributions across batches

#### `find_top_mols/`
Extract top-scoring molecules from docking results:
- `find_top_n.py` - Find top N molecules by CNN_VS or smina affinity score

#### `hit_expansion/`
Round 2 hit expansion workflow:
- `scripts/` - Adapted batch_selection scripts for hit expansion
- `docking/gen_docking_cmds.py` - Generate focused docking commands
- `final_curation.ipynb` - Final curation of hit expansion candidates
- `find_hit_poses.ipynb` - Identify binding poses of confirmed hits
- `*.csv` - Curated compound lists and experimental data

#### `hit_expansion_dockedpose_extraction/`
- `extract_docked_poses.py` - Extract docked poses for confirmed binders

#### `merged_selection/`
- `analysis.ipynb` - Analysis of merged candidate selections

#### `denovo_design/`
- Exploratory de novo design work (not used in final submission)

#### `manuscript/`
LaTeX source for the publication:
- `cache2.tex` - Main manuscript
- `cache2_appendix.tex` - Supplementary information
- `figures/` - Publication figures

### Data Directories (Not Tracked in Git)

The following directories contain large data files and are excluded from version control:

- `batch_data/batch_[0-5]/*/results/` - Docking results per batch (~100k molecules each)
- `enamine/enamine_splits/` - Split SMILES files from Enamine REAL
- `enamine/processed_splits/` - Fingerprinted database chunks (~4000 .npz files)
- `surrogate_models/trained_models/` - Serialized XGBoost models
- `surrogate_models/features_and_labels/` - Training data for models

## Workflow

### Round 1: Active Learning Pipeline

```
1. Initial Docking
   └── Randomly sample 100k molecules → dock with gnina

2. Train Surrogate Model
   └── XGBoost on RDKit Morgan fingerprints → predict CNN_VS scores

3. Predict & Select
   └── Score entire 4.4B database → select top 100k undocked molecules

4. Iterate (5-6 rounds)
   └── Dock selected molecules → retrain model → repeat

5. Final Selection
   └── Curate top molecules by score and diversity for submission
```

### Round 2: Hit Expansion

```
1. Similarity Search
   └── Find Enamine REAL neighbors (Tanimoto > 0.6) of Round 1 hits

2. Multi-condition Docking
   └── Dock analogs against:
       - 2 protein structures (5RLZ, 7CXM)
       - 2 pocket definitions (hit-based, RNA-binding residues)

3. Ranking & Selection
   └── Select top analogs per parent hit for submission
```

## Dependencies

- **Python 3.x**
- **RDKit** - Molecular fingerprints, conformer generation
- **XGBoost** - Surrogate model training
- **gnina** - GPU-accelerated molecular docking
- **NumPy, SciPy, pandas** - Data processing
- **joblib** - Parallel processing
- **SLURM** - HPC job scheduling

## Related Resources

- Arun's initial work: `/net/pulsar/home/koes/arung/cache-challenge2`
- CACHE Challenge publication: Herasymenko et al. 2025

## Authors

Koes Lab, University of Pittsburgh

## Citation

If you use this code, please cite the CACHE Challenge 2 publication and our team's methodology paper.
