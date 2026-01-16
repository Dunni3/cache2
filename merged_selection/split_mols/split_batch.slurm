#!/bin/bash
#SBATCH -J splitbatch
#SBATCH -c 1
#SBATCH --mem=2GB
#SBATCH --partition=dept_cpu
#SBATCH -o split_batch.out
#SBATCH -e split_batch.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python /net/dali/home/mscbio/icd3/cache_competition_2/batch_selection/split_batch.py \
--smi_file=/net/dali/home/mscbio/icd3/cache_competition_2/merged_selection/candidate_mols.txt \
--output_dir=results/ \
--mols_per_file=20