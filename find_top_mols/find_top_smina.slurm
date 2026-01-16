#!/bin/bash
#SBATCH -J sminatop
#SBATCH -c 1
#SBATCH --mem=4GB
#SBATCH --partition=dept_cpu
#SBATCH -o top_smina.out
#SBATCH -e top_smina.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python find_top_n.py --output_file top_smina.sdf.gz --prop minimizedAffinity