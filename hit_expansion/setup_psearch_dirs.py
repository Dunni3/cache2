from pathlib import Path
from shutil import copyfile

root_dir = Path('parent_ligands')

# collect files from parent_0/parallel_search to be copied over into other parent dirs
psearch_files = []
for psearch_file in (root_dir / 'parent_0' / 'parallel_search').iterdir():
    # contiue if psearch_file is not a file
    if psearch_file.is_dir():
        continue

    # skip the search_cmds.txt file
    if psearch_file.name == 'search_cmds.txt':
        continue

    psearch_files.append(psearch_file)


for parent_dir in root_dir.iterdir():

    # skip if this is parent_0
    if parent_dir.name == 'parent_0':
        continue

    psearch_dir = parent_dir / 'parallel_search'

    for psearch_file in psearch_files:
        psearch_file_dst = psearch_dir / psearch_file.name
        copyfile(psearch_file, psearch_file_dst)

