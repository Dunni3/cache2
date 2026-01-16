#!/bin/bash
#SBATCH -J cnntop
#SBATCH -c 1
#SBATCH --mem=4GB
#SBATCH --partition=dept_cpu
#SBATCH -o top_cnnvs.out
#SBATCH -e top_cnnvs.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python find_top_n.py --output_file top_cnnvs.sdf.gz