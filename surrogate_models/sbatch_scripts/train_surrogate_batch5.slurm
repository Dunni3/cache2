#!/bin/bash

#SBATCH --job-name=cc2-train
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=8
#SBATCH --partition=dept_cpu
#SBATCH --mem=32GB
#SBATCH --error=sbatch_output/train_batch5.out
#SBATCH --output=sbatch_output/train_batch5.out
#SBATCH --mail-type=ALL
#SBATCH --mail-user=ian.dunn@pitt.edu

# the purpose of this batch script is to train the surrogate model
# the surrogate model is trained on features and labels from batch 0
# subsequently, this trained surrogate model will be used to select batch 1
# trained models are named after the step that they will be used on.
# surrogate model n is trained on data from batches {0,...,n-1}

source ~/.bashrc
module load anaconda/3-cluster
conda activate cache2

python ../surrogate_model_scripts/train.py \
--output_dir ../trained_models/batch5 \
--prefix batch5 \
--n_jobs 8 \
--data_files ../features_and_labels/batch0.npz ../features_and_labels/batch1.npz ../features_and_labels/batch2.npz ../features_and_labels/batch3.npz ../features_and_labels/batch4.npz \
--label cnn_vs