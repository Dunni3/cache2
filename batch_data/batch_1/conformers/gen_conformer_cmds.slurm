#!/bin/bash
#SBATCH -J confcmds
#SBATCH -c 1
#SBATCH --mem=2GB
#SBATCH --partition=dept_cpu
#SBATCH -o gen_cmds.out
#SBATCH -e gen_cmds.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python ../../../batch_selection/make_conformers_gen_cmds.py \
--splits_dir=../split_batch/results \
--output_dir=results/ 