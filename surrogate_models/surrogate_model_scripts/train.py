import argparse
# from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
from sklearn.metrics import r2_score
import numpy as np
import pickle as pkl
from pathlib import Path
import time

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--output_dir', type=str, default="model.pkl", help='file to write trained/pickled model to')
    p.add_argument('--prefix', type=str, default='bloop', help='prefix to add to output file')
    p.add_argument('--n_jobs', type=int, default=1, help='number of parallel jobs to run')
    p.add_argument('--max_depth', type=int, default=5, help='max depth of random forest')
    p.add_argument('--data_files', action='store', type=str, nargs="*", help='files containing features and labels to train on')
    p.add_argument('--label', type=str, default='labels')
    args = p.parse_args()
    return args

if __name__ == "__main__":
    args = parse_args()

    # load features and labels
    features_list = []
    labels_list = []
    for data_file in args.data_files:
        file_contents = np.load(data_file)
        file_features, file_labels = file_contents['features'], file_contents[args.label]
        features_list.append(file_features)
        labels_list.append(file_labels)

    features = np.concatenate(features_list, axis=0)
    labels = np.concatenate(labels_list)

    # train model
    start = time.time()
    model = xgb.XGBRegressor(max_depth=args.max_depth, n_jobs=args.n_jobs)
    model.fit(features, labels)
    print(f'model trained in {time.time() - start:.0f} seconds')

    # create output dir if it doesn't exist
    output_dir = Path(args.output_dir)
    if not output_dir.exists():
        output_dir.mkdir(parents=True)

    # determine paths of output files
    model_file = output_dir / f'{args.prefix}_model.pkl'
    args_file = output_dir / f'{args.prefix}_args.pkl'
    score_file = output_dir / f'{args.prefix}_r2score.pkl'

    # save model
    with open(model_file, 'wb') as f:
        pkl.dump(model, f)

    # save args file
    with open(args_file, 'wb') as f:
        pkl.dump(args, f)

    # compute r2
    y_pred = model.predict(features)
    r2 = r2_score(labels, y_pred)
    with open(score_file, 'wb') as f:
        pkl.dump(r2, f)
