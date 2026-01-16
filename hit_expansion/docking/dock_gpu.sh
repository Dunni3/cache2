#!/bin/bash
#SBATCH -J docking
#SBATCH -c 4
#SBATCH --partition=dept_gpu
#SBATCH -o slurm_output_2/%A_%a.out
#SBATCH -e slurm_output_2/%A_%a.err
#SBATCH --mail-type=fail
#SBATCH --mail-user=ian.dunn@pitt.edu
#SBATCH --gres=gpu:1
#SBATCH --exclude=g102,g104,g122,g123

export PATH=/net/pulsar/home/koes/dkoes/local/bin:$PATH
export LD_LIBRARY_PATH=/net/pulsar/home/koes/dkoes/local/lib:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/net/pulsar/home/koes/dkoes/git/rdkit/lib:$LD_LIBRARY_PATH
export PYTHONPATH=/net/pulsar/home/koes/dkoes/local/lib/python3.8/site-packages/:/net/pulsar/home/koes/dkoes/git/rdkit:/net/pulsar/home/koes/dkoes/git/rdkit/Contrib:$PYTHONPATH

cmd=`sed -n "${SLURM_ARRAY_TASK_ID}p" docking_cmds.txt`

# execute cmd and record the runtime
start=`date +%s`
eval $cmd
end=`date +%s`
runtime=$((end-start))

# print runtime to the screen
echo "Runtime: $runtime"

exit