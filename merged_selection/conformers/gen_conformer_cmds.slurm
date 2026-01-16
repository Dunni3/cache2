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
python /net/dali/home/mscbio/icd3/cache_competition_2/batch_selection/make_conformers_gen_cmds.py \
--splits_dir=../split_mols/results \
--output_dir=results/ 