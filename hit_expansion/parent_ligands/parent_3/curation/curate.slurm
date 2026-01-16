#!/bin/bash
#SBATCH -J curate
#SBATCH -c 1
#SBATCH --partition=dept_cpu
#SBATCH -o curate.out
#SBATCH -e curate.out
# #SBATCH --mem=16GB

# setup environment
source ~/.bashrc
conda activate cache2

# curate
python /net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/scripts/curate_batch.py \
--result_dir=../parallel_search/results \
--output_file=similarity_results.smi