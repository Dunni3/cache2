from pathlib import Path

n_cpus = 4
gnina_output_dir = Path('gnina_output').resolve()
gnina_output_dir.mkdir(exist_ok=True)

receptors_dir = '/net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/hit_expansion_docking_inputs/receptors'
autoligs_dir = '/net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/hit_expansion_docking_inputs/autoligs'

# convert receptors_dir and autoligs_dir to Path objects
receptors_dir = Path(receptors_dir)
autoligs_dir = Path(autoligs_dir)

parent_ligs_dir = Path('/net/dali/home/mscbio/icd3/cache_competition_2/hit_expansion/parent_ligands')

lig_files = {}
for parent_lig_dir in parent_ligs_dir.iterdir():

    lig_files[parent_lig_dir.name] = []

    conformers_dir = parent_lig_dir / 'conformers' / 'results'

    for conformer_file in conformers_dir.iterdir():
        lig_files[parent_lig_dir.name].append(conformer_file)


cmds = []
for parent_lig in lig_files.keys():

    for lig_file in lig_files[parent_lig]:
        for receptor_file in receptors_dir.iterdir():
            for autolig in autoligs_dir.iterdir():

                # construct output file
                split_name = '_'.join(lig_file.stem.split('_')[-2:])
                output_file = gnina_output_dir / f'{parent_lig}_{split_name}_{receptor_file.stem}_{autolig.stem}.sdf.gz'

                # construct command
                cmd = f'gnina -r {receptor_file} -l {lig_file} --autobox_ligand {autolig} -o {output_file} --cpu {n_cpus}'
                cmds.append(cmd)

with open('docking_cmds.txt', 'w') as f:
    f.write('\n'.join(cmds))
