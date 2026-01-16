#!/bin/bash
#SBATCH -J dockcmds
#SBATCH -c 1
#SBATCH --mem=2GB
#SBATCH --partition=dept_cpu
#SBATCH -o gen_cmds.out
#SBATCH -e gen_cmds.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python ../../../batch_selection/gen_docking_cmds.py \
--conformers_dir=../conformers/results \
--output_dir=results/
