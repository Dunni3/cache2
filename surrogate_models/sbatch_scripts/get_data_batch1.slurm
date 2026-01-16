#!/bin/bash

#SBATCH --job-name=feats_n_labels

#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --partition=dept_cpu
#SBATCH --cpus-per-task=1
#SBATCH --mail-type=None
#SBATCH --mem=8GB
#SBATCH --error=sbatch_output/get_data_batch1.stderr
#SBATCH --output=sbatch_output/get_data_batch1.stdout

# the purpose of this batch script is to extract all the features and labels to train the surrogate model for batch 2 (features and labels are from docked molecules of batch 1)

source ~/.bashrc
module load anaconda/3-cluster
conda activate cache2


python ../surrogate_model_scripts/get_features_labels.py --output_file ../features_and_labels/batch1.npz /net/dali/home/mscbio/icd3/cache_competition_2/batch_data/batch_1/dock/results