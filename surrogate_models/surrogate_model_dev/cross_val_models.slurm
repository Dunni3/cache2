#!/bin/bash
#SBATCH -J cacheCV
#SBATCH -c 4
#SBATCH --partition=dept_cpu
#SBATCH --mem=16GB
#SBATCH -o cross_val_slurm_output/cv-%A_%a.out
#SBATCH -e cross_val_slurm_output/cv-%A_%a.err
#SBATCH --mail-type=fail
#SBATCH --mail-user=ian.dunn@pitt.edu

source ~/.bashrc
cd $SLURM_SUBMIT_DIR
conda activate cache2

# get command from commands file
cmd=`sed -n "${SLURM_ARRAY_TASK_ID}p" cross_val_cmds.txt`

# otherwise, start docking
eval $cmd
exit