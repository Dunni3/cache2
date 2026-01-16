from pathlib import Path
from shutil import copyfile

root_dir = Path('parent_ligands')

# collect files from parent_0/parallel_search to be copied over into other parent dirs
src_files = [
    '/net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/parent_ligands/parent_0/split_batch/split_batch.slurm'
]
src_files = [Path(src_file) for src_file in src_files]

for parent_dir in root_dir.iterdir():

    # skip if this is parent_0
    if parent_dir.name == 'parent_0':
        continue

    subdir = parent_dir / 'split_batch'

    for src_file in src_files:
        copyfile(src_file, subdir / src_file.name)

    (subdir / 'results').mkdir(exist_ok=True)

