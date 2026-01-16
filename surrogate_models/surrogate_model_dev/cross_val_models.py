import argparse
import pickle as pkl
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LassoCV, LinearRegression
from sklearn.model_selection import cross_validate
from sklearn.utils import shuffle

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument('--output_dir', type=str, default="./", help='directory to write outputs to')
    p.add_argument('--prefix', type=str, default='bloop', help='prefix to add to ')
    p.add_argument('--rf_depth', type=int, default=300, help='max depth of random forest')
    p.add_argument('--data_files', action='store', type=str, nargs="*", help='files containing features and labels to train on')
    p.add_argument('--model', type=str)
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
    features, labels = shuffle(features, labels)


    # get model
    if args.model == 'linear':
        model = LinearRegression()
    elif args.model == 'lasso':
        model = LassoCV(n_alphas=10)
    elif args.model == 'rf':
        model = RandomForestRegressor(max_depth=args.rf_depth)
    elif args.model == 'xgb':
        model = GradientBoostingRegressor(max_depth=args.rf_depth)
    elif args.model == 'xgboost':
        import xgboost as xgb
        model = xgb.XGBRegressor(max_depth=args.rf_depth, n_estimators=100)
    else:
        raise ValueError('invalid model specification')
    
    scores = cross_validate(model,
    features, labels, scoring=['r2', 'neg_root_mean_squared_error'], cv=4, return_estimator=True, n_jobs=4)


    output_file_name = f'{args.prefix}_{args.model}_cvscores.pkl'
    output_file = Path(args.output_dir) / output_file_name
    with open(output_file, 'wb') as f:
        pkl.dump(scores, f)
