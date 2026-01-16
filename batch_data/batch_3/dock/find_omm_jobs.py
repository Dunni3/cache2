from pathlib import Path
import time
import gzip
from itertools import groupby
from operator import itemgetter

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


slurm_output_dir = '/net/dali/home/mscbio/icd3/cache_competition_2/batch_data/batch_3/dock/slurm_output'

start = time.time()
bad_slurm_ids = []
slurm_files_to_remove = []
for file_idx, slurm_file in enumerate(walk(slurm_output_dir)):

    # skip not error files
    if slurm_file.suffix != ".err":
        continue

    # get array id
    slurm_array_id = slurm_file.stem.split('_')[-1]
    slurm_array_id = int(slurm_array_id)

    # check if this job ran out of memory
    with open(slurm_file, 'r') as f:

        f_read = f.read()


        bad_job = False
        if "out of memory" in f_read:
            bad_job = True
            print(f'OOM job, array_id={slurm_array_id}', flush=True)
        elif "CUBLAS_STATUS_NOT_INITIALIZED" in f_read:
            bad_job = True
            print(f'CUBLAS job, array_id={slurm_array_id}', flush=True)
        elif "all CUDA-capable devices are busy or unavailable" in f_read:
            bad_job = True
            print(f'CUDA-capable error {slurm_array_id=}')
        if bad_job:
            bad_slurm_ids.append(slurm_array_id)
            slurm_files_to_remove.append(slurm_file)

    
    

fix_file = 'rerun_oom_jobs.sh'
with open(fix_file, 'w') as f:
    bad_slurm_ids = sorted(bad_slurm_ids)

    # for k, g in groupby(enumerate(bad_slurm_ids), lambda ix : ix[0] - ix[1]):
    #     conseq_jobs = list(map(itemgetter(1), g))

    #     if conseq_jobs[0] > 700:
    #         job_type = 'gpu'
    #     else:
    #         job_type = 'cpu'

    cpu_ids = [ str(id) for id in bad_slurm_ids if id < 701 ]
    gpu_ids = [ str(id) for id in bad_slurm_ids if id > 700 ]
        
    f.write(f'sbatch --array {",".join(cpu_ids)} dock_cpu.slurm\n')
    f.write(f'sbatch --array {",".join(gpu_ids)} dock_gpu.slurm\n')


rm_file = 'remove_oom_outputs.sh'
with open(rm_file, 'w') as f:
    for err_file in slurm_files_to_remove:

        out_file = err_file.parent / f'{err_file.stem}.out'

        f.write(f'rm {err_file}\n')
        f.write(f'rm {out_file}\n')