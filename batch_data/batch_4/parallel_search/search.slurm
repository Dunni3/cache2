#!/bin/bash
#SBATCH -J psearch
#SBATCH -c 8
#SBATCH --mem=12GB
#SBATCH --partition=any_cpu,any_gpu
#SBATCH -o slurm_output/search-%A_%a.out
#SBATCH -e slurm_output/search-%A_%a.out
#SBATCH --mail-type=fail
#SBATCH --mail-user=ian.dunn@pitt.edu
#SBATCH --exclude=g013

source ~/.bashrc
conda activate cache2
# get command from text file
cmd=`sed -n "${SLURM_ARRAY_TASK_ID}p" search_cmds.txt`

# otherwise, start docking
eval $cmd
exit