#!/bin/bash
#SBATCH -J confcmds
#SBATCH -c 1
#SBATCH --partition=dept_cpu
#SBATCH -o gen_cmds.out
#SBATCH -e gen_cmds.out

# setup environment
source ~/.bashrc
conda activate cache2

# split the batch
python /net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/scripts/make_conformers_gen_cmds.py \
--splits_dir=../split_batch/results \
--output_dir=results/ 