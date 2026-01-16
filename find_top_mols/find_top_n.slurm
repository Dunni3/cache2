#!/bin/bash
#SBATCH -J topn
#SBATCH -c 1
#SBATCH --mem=4GB
#SBATCH --partition=dept_cpu
#SBATCH -o find_top_n.out
#SBATCH -e find_top_n.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python find_top_n.py