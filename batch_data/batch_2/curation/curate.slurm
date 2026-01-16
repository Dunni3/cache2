#!/bin/bash
#SBATCH -J curate
#SBATCH -c 32
#SBATCH --mem=12GB
#SBATCH --partition=dept_cpu
#SBATCH -o curate.out
#SBATCH -e curate.out

# setup environment
source ~/.bashrc
conda activate cache2

# curate
python ../../../batch_selection/curate_batch.py \
--result_dir=../parallel_search/results \
--output_file=./batch_2.smi