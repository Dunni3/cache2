from pathlib import Path

output_dir = Path('slurm_output')

err_strs = [ 'Killed', 'NODE FAILURE', 'Assertion', 'emory', 'CANCELLED']

bad_job_ids = []

# find bad jobs
for output_file in output_dir.iterdir():

    slurm_array_id = output_file.stem.split('_')[1]
    try:
        slurm_array_id = int(slurm_array_id)
    except ValueError:
        continue

    with open(output_file, 'r') as f:
        file_contents = f.read()

    for err_str in err_strs:
        if err_str in file_contents:
            bad_job_ids.append(slurm_array_id)
            break

# write out bad job ids
bad_job_ids = sorted(bad_job_ids)
bad_job_ids = [ str(x) for x in bad_job_ids ]
cmd = f'sbatch --array {",".join(bad_job_ids)} parallel_search.slurm'
print(f'{len(bad_job_ids)} bad jobs found', flush=True)
print(cmd, flush=True)