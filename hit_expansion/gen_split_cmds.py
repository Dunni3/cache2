from pathlib import Path

root_dir = Path('parent_ligands')


cmds = []
for parent_dir in root_dir.iterdir():

    split_slurm_script = parent_dir.resolve() / 'split_batch' / 'split_batch.slurm'
    cmd = f'sbatch {split_slurm_script}'
    cmds.append(cmd)

with open('split_batch_cmds.txt', 'w') as f:
    f.write('\n'.join(cmds))