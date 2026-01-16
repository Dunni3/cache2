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
python /net/dali/home/mscbio/icd3/cache_competition_2/batch_selection/parallel_search_gen_cmds.py \
--cmd_file=/net/dali/home/mscbio/icd3/cache_competition_2/batch_data/batch_5/parallel_search/search_cmds.txt \
--model_dir=/net/dali/home/mscbio/icd3/cache_competition_2/surrogate_models/trained_models/batch5 \
--output_dir=/net/dali/home/mscbio/icd3/cache_competition_2/batch_data/batch_5/parallel_search/results \
--chunk_dir=/net/dali/home/mscbio/icd3/cache_competition_2/enamine/processed_splits \
--id_sets ../../batch_0/batch_0_idset.pkl ../../batch_1/idset/batch_1_idset.pkl ../../batch_2/idset/batch_2_idset.pkl ../../batch_3/idset/batch_3_idset.pkl ../../batch_4/idset/batch_4_idset.pkl \
--n_mols=250