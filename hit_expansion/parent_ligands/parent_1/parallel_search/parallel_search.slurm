#!/bin/bash
#SBATCH -J psearch
#SBATCH -c 1
#SBATCH --partition=dept_cpu
#SBATCH -o slurm_output/search-%A_%a.out
#SBATCH -e slurm_output/search-%A_%a.out
#SBATCH --mail-type=fail
#SBATCH --mail-user=ian.dunn@pitt.edu
# #SBATCH --mem=16GB

hostname

source ~/.bashrc
conda activate cache2
# get command from text file
cmd=`sed -n "${SLURM_ARRAY_TASK_ID}p" search_cmds.txt`

eval $cmd
exit