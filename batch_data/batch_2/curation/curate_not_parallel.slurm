#!/bin/bash
#SBATCH -J curatenp
#SBATCH -c 1
#SBATCH --mem=12GB
#SBATCH --partition=dept_cpu
#SBATCH -o curate_np.out
#SBATCH -e curate_np.out

# setup environment
source ~/.bashrc
conda activate cache2

# curate
python ../../../batch_selection/curate_batch.py \
--result_dir=../parallel_search/results \
--output_file=./batch_2_np.smi \
--not_parallel