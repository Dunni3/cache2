#!/bin/bash
#SBATCH -J curate
#SBATCH -c 1
#SBATCH --mem=8GB
#SBATCH --partition=dept_cpu
#SBATCH -o curate.out
#SBATCH -e curate.out

# setup environment
source ~/.bashrc
conda activate cache2

# curate
python ../../../batch_selection/curate_batch.py \
--result_dir=../parallel_search/results \
--output_file=../batch_1.smi