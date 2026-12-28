"""Rebuild the test classifier using CUPPA 2.5.1 and upstream mock tables only."""

import argparse
import hashlib
from pathlib import Path

import pandas as pd
from cuppa.classifier.cuppa_classifier import CuppaClassifier
from cuppa.runners.training_runner import TrainingRunner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("training_data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    for name, digest in {
        "features.tsv.gz": "b201ade3798367c9eaf9bb79b59081464793966440a40a64256a2129f409b569",
        "metadata.tsv": "a83d08d149ec4d2a0c0918f8371a37ace8a7a9644129f794b0c85b6f0cfb47d3",
        "fusion_overrides.tsv": "dd7f5d893429c511e2a69c435ecdd080ff0c9637a39100ee9484bc511f307246",
    }.items():
        if hashlib.sha256((args.training_data / name).read_bytes()).hexdigest() != digest:
            parser.error(f"Unexpected mock training input {name}")
    features = pd.read_csv(args.training_data / "features.tsv.gz", sep="\t", index_col=0)
    labels = pd.read_csv(args.training_data / "metadata.tsv", sep="\t", index_col=0)["CancerSubtype"]
    features.columns = features.columns.str.replace("gen_pos.", "gen_pos.chr", regex=False)
    # Force selection of all feature groups needed by the plotting code.
    # These invented associations make the model unsuitable for inference.
    for feature, label in (("trait.is_male", "Prostate"), ("virus.HPV", "AML"),
                           ("driver.TEST.mut", "Lung"), ("fusion.TEST_EXAMPLE", "Breast")):
        features["event." + feature] = (labels == label).astype(int)
    overrides = str(args.training_data / "fusion_overrides.tsv")
    features = features.fillna(-1e-8)
    model = CuppaClassifier(fusion_overrides_path=overrides)
    model.fit(features, labels)
    runner = TrainingRunner(features_path="", output_dir=str(args.output.parent), metadata_path="",
                            fusion_overrides_path=overrides, cv_folds=3, n_jobs=1, cache_training=False)
    runner.X, runner.y, runner.y_split = features, labels, labels
    runner.cv_fit()
    runner.get_cv_predictions()
    runner.get_cv_pred_summ()
    runner.get_cv_performance()
    model.cv_performance = runner.cv_performance
    model.to_file(str(args.output))


if __name__ == "__main__":
    main()
