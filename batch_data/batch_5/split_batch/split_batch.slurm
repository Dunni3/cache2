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
python ../../../batch_selection/split_batch.py \
--smi_file=../curation/batch_5.smi \
--output_dir=results/