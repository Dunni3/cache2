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
--query_smi "CC(C)(C)NS(c1ccc(C(Nc2ccc(CC(Nc3ccccc3F)=O)cc2)=O)o1)(=O)=O" \
--cmd_file=search_cmds.txt \
--output_dir=results \
--chunk_dir=/net/dali/home/mscbio/icd3/cache_competition_2/enamine/processed_splits \
--min_similarity=0.7