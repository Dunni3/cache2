#!/bin/bash
#SBATCH -J dockcmds
#SBATCH -c 1
#SBATCH --mem=2GB
#SBATCH --partition=dept_cpu
#SBATCH -o gen_cmds.out
#SBATCH -e gen_cmds.out

# setup environment
source ~/.bashrc
conda activate cache2

python /net/dali/home/mscbio/icd3/cache_competition_2/batch_selection/gen_docking_cmds.py \
--conformers_dir=../conformers/results \
--output_dir=results/ \
--rec=/net/dali/home/mscbio/icd3/cache_competition_2/merged_selection/docking_inputs/7xcm_receptor.pdb \
--autobox_ligand=/net/dali/home/mscbio/icd3/cache_competition_2/merged_selection/docking_inputs/binding_residues.sdf \
--cpu=8 \
--exhaustiveness=16
