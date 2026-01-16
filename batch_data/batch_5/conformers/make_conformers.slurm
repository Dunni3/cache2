#!/bin/bash
#SBATCH -J confgen
#SBATCH -c 1
#SBATCH --mem=4GB
#SBATCH --partition=any_cpu,any_gpu
#SBATCH -o slurm_output/%A_%a.out
#SBATCH -e slurm_output/%A_%a.out
#SBATCH --mail-type=fail
#SBATCH --mail-user=ian.dunn@pitt.edu

hostname

source ~/.bashrc
conda activate cache2
# get command from text file
cmd=`sed -n "${SLURM_ARRAY_TASK_ID}p" make_conformers_cmds.txt`

# otherwise, start docking
eval $cmd
exit