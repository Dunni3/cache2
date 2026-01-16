#!/bin/bash
#SBATCH -J splitbatch
#SBATCH -c 1
#SBATCH --partition=dept_cpu
#SBATCH -o split_batch.out
#SBATCH -e split_batch.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python /net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/scripts/split_batch.py \
--smi_file=../curation/enamine_similarity_results.smi \
--output_dir=results/ \
--mols_per_file=50