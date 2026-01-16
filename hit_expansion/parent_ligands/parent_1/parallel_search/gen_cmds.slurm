#!/bin/bash
#SBATCH -J gencmds
#SBATCH -c 1
#SBATCH --mem=2GB
#SBATCH --partition=dept_cpu
#SBATCH -o slurm_output/gen_cmds.out
#SBATCH -e slurm_output/gen_cmds.out

# setup environment
source ~/.bashrc
conda activate cache2

# generate command file for parallel search 
python /net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/scripts/parallel_search_gen_cmds.py \
--query_smi "Cc1ccc(C(NCCC(=O)OCC(Nc2ccc(cc2)NC(c2cccs2)=O)=O)=O)c(c1)O" \
--cmd_file=search_cmds.txt \
--output_dir=results \
--chunk_dir=/net/dali/home/mscbio/icd3/cache_competition_2/enamine/processed_splits \
--min_similarity=0.7 