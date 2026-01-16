from pathlib import Path

#  these paths are now all incorrect because my home directory has been moved

input_files = [
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_6_21_346M_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_22_23_403M_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_24_338M_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_25_495M_CXSMILES.cxsmiles.bz2'
]

input_files += [
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_26_730M_Part_1_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_26_730M_Part_2_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_27_967M_Part_1_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_27_967M_Part_2_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_28_887M_Part_1_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_28_887M_Part_2_CXSMILES.cxsmiles.bz2',
    '/net/dali/home/mscbio/icd3/cache_competition/enamine/Enamine_REAL_HAC_29_38_326M_CXSMILES.cxsmiles.bz2'
]

cmd_file = open('split_enamine_cmds.txt', 'w')

for input_file in input_files:
    # cmd = f'python split_enamine.py {input_file}' + '\n'
    cmd = f'python split_enamine.py --enamine_file {input_file}\n'
    cmd_file.write(cmd)