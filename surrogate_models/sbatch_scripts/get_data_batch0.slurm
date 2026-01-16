#!/bin/bash

#SBATCH --job-name=feats_n_labels

#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --partition=dept_cpu
#SBATCH --cpus-per-task=1
#SBATCH --mail-type=None
#SBATCH --mem=8GB
#SBATCH --error=sbatch_output/get_data_batch0.out
#SBATCH --output=sbatch_output/get_data_batch0.out

# the purpose of this batch script is to extract all the features and labels to train the surrogate model for the first batch of docked molecules

source ~/.bashrc
module load anaconda/3-cluster
conda activate cache2


python ../surrogate_model_scripts/get_features_labels.py --output_file ../features_and_labels/batch0.npz /net/pulsar/home/koes/arung/cache-challenge2/docking_results