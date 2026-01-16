from pathlib import Path

def walk(path): 
    for p in Path(path).iterdir(): 
        if p.is_dir(): 
            yield from walk(p)
            continue
        yield p.resolve()

splits_dir = '/net/dali/home/mscbio/icd3/cache_competition_2/enamine/enamine_splits'

f = open('process_splits_cmds.txt', 'w')

for split_file in walk(splits_dir):
    cmd = f'python process_splits.py --chunk_file {split_file}\n'
    f.write(cmd)
