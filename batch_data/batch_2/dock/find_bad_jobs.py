from pathlib import Path
import time
import gzip

def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()

def count_mols(sdf_file_path: Path):

    if len(sdf_file_path.suffixes) > 1:
        sdf_file = gzip.open(sdf_file_path, 'rt')
    else:
        sdf_file = open(sdf_file_path)

    n_mols = 0
    for line in sdf_file:
        if line.startswith('$$$$'):
            n_mols += 1
            
    return n_mols


# slurm_output_dir = '/net/dali/home/mscbio/icd3/cache_competition_2/batch_data/batch_1/conformers/slurm_output'
cmd_file_path = '/net/dali/home/mscbio/icd3/cache_competition_2/batch_data/batch_2/dock/docking_cmds.txt'

cmd_file = open(cmd_file_path, 'r')
start = time.time()
bad_slurm_ids = []
for line_idx, line in enumerate(cmd_file):

    if line_idx % 100 == 0:
        print(f'line={line_idx}, time_gap={(time.time() - start)/60:.1f} mins', flush=True)

    slurm_array_id = line_idx + 1

    if slurm_array_id < 500:
        continue

    cmd = line.strip().split(' ')

    output_file_path = Path(cmd[8])
    input_file_path = Path(cmd[4])

    n_mols_out = count_mols(output_file_path)
    n_mols_in = count_mols(input_file_path)

    if n_mols_out != 9*n_mols_in:
        bad_slurm_ids.append(slurm_array_id)
        print(f'bad job found, array_id={slurm_array_id}, {n_mols_in=}, {n_mols_out=}', flush=True)

fix_file = 'rerun_bad_jobs.sh'
with open(fix_file, 'w') as f:
    for array_id in bad_slurm_ids:
        f.write(f'sbatch --array {array_id}-{array_id} dock_gpu.slurm\n')
        # f.write(f'{array_id}\n')