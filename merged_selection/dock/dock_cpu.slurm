#!/bin/bash
#SBATCH -J cpudock
#SBATCH -c 8
#SBATCH --partition=any_cpu,any_gpu
#SBATCH -o slurm_output/docked-%A_%a.out
#SBATCH -e slurm_output/docked-%A_%a.err
#SBATCH --mail-type=fail
#SBATCH --mail-user=ian.dunn@pitt.edu
#SBATCH --exclude=g102,g104,g122,g123,g001,g013
# #SBATCH --gres=gpu:1
# #SBATCH --mem=12GB

hostname

export PATH=/net/pulsar/home/koes/dkoes/local/bin:$PATH
export LD_LIBRARY_PATH=/net/pulsar/home/koes/dkoes/local/lib:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/net/pulsar/home/koes/dkoes/git/rdkit/lib:$LD_LIBRARY_PATH
export PYTHONPATH=/net/pulsar/home/koes/dkoes/local/lib/python3.8/site-packages/:/net/pulsar/home/koes/dkoes/git/rdkit:/net/pulsar/home/koes/dkoes/git/rdkit/Contrib:$PYTHONPATH

# module load cudas

cmd=`sed -n "${SLURM_ARRAY_TASK_ID}p" docking_cmds.txt`

start=`date +%s`
eval $cmd
end=`date +%s`
runtime=$((end-start))
echo "docking_runtime: $runtime"

exit