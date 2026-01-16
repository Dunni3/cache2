#!/bin/bash
#SBATCH -J idset
#SBATCH -c 1
#SBATCH --mem=2GB
#SBATCH --partition=dept_cpu
#SBATCH -o generate_idset.out
#SBATCH -e generate_idset.out

# setup environment
source ~/.bashrc
conda activate cache2

# run script
python generate_idset.py