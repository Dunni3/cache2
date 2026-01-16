#!/bin/bash
#SBATCH -J splitproc
#SBATCH -c 1
#SBATCH --mem=8GB
#SBATCH --partition=any_cpu,any_gpu
#SBATCH -o fix_splits_slurm_output/split-%A_%a.out
#SBATCH -e fix_splits_slurm_output/split-%A_%a.out
#SBATCH --mail-type=fail
#SBATCH --mail-user=ian.dunn@pitt.edu

source ~/.bashrc
conda activate cache2
# get command from text file
cmd=`sed -n "${SLURM_ARRAY_TASK_ID}p" fix_splits_cmds.txt`

# otherwise, start docking
eval $cmd
exit