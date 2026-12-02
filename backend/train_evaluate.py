from __future__ import annotations

import argparse
import json
import joblib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay

from app.ml_model import MODEL_BUNDLE_PATH, build_serving_bundle, evaluate_models


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare baseline and tuned classifiers on a shared stratified holdout set."
    )
    parser.add_argument(
        "--output-dir",
        default="artifacts",
        help="Directory where the CSV results and evaluation charts will be saved.",
    )
    return parser.parse_args()


def save_confusion_matrices(results: dict, output_dir: Path) -> None:
    model_names = list(results)
    figure, axes = plt.subplots(2, 3, figsize=(14, 9))

    for axis, model_name in zip(axes.flat, model_names):
        matrix = np.asarray(
            results[model_name]["confusion_matrix"]["matrix"],
            dtype=int,
        )
        display = ConfusionMatrixDisplay(
            confusion_matrix=matrix,
            display_labels=["Class 0", "Class 1"],
        )
        display.plot(ax=axis, colorbar=False, values_format="d")
        axis.set_title(model_name)

    for axis in axes.flat[len(model_names):]:
        axis.axis("off")

    figure.suptitle("Confusion Matrices — Shared Holdout Test Set")
    figure.tight_layout()
    figure.savefig(
        output_dir / "confusion_matrix.png",
        dpi=180,
        bbox_inches="tight",
    )
    plt.close(figure)


def save_roc_curves(results: dict, output_dir: Path) -> None:
    figure, axis = plt.subplots(figsize=(9, 7))

    for model_name, result in results.items():
        curve = result["roc_curve_points"]
        auc = result["metrics"]["roc_auc"]
        axis.plot(
            curve["fpr"],
            curve["tpr"],
            label=f"{model_name} (AUC={auc:.3f})",
        )

    axis.plot([0, 1], [0, 1], "--", label="Chance")
    axis.set(
        xlabel="False Positive Rate",
        ylabel="True Positive Rate",
        title="ROC Curves — Shared Holdout Test Set",
        xlim=(0, 1),
        ylim=(0, 1.02),
    )
    axis.legend(loc="lower right")
    axis.grid(alpha=0.25)
    figure.tight_layout()
    figure.savefig(
        output_dir / "roc_curves.png",
        dpi=180,
        bbox_inches="tight",
    )
    plt.close(figure)


def save_accuracy_chart(table: pd.DataFrame, output_dir: Path) -> None:
    figure, axis = plt.subplots(figsize=(10, 6))
    axis.bar(table["model"], table["accuracy"])
    axis.set(
        ylabel="Accuracy",
        title="Accuracy Comparison — Shared Holdout Test Set",
        ylim=(0, 1),
    )
    axis.tick_params(axis="x", rotation=20)
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    figure.savefig(
        output_dir / "accuracy_bar.png",
        dpi=180,
        bbox_inches="tight",
    )
    plt.close(figure)


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    evaluation = evaluate_models()
    serving_bundle = build_serving_bundle(evaluation)
    MODEL_BUNDLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(serving_bundle, MODEL_BUNDLE_PATH, compress=3)
    results = evaluation["results"]
    rows = [
        {"model": model_name, **result["metrics"]}
        for model_name, result in results.items()
    ]
    table = pd.DataFrame(rows)
    table.to_csv(output_dir / "results.csv", index=False)

    print("\nModel comparison — all eight Pima features; shared stratified 80/20 holdout")
    print("Hyperparameter selection: RandomizedSearchCV, training partition only, 5-fold ROC-AUC")
    for model_name in results:
        print(f"{model_name} best CV ROC-AUC: {evaluation['best_cv_roc_auc'][model_name]}")
        print(f"{model_name} best parameters: {evaluation['best_params'][model_name]}")
    (output_dir / "best_params.json").write_text(
        json.dumps({"scoring": evaluation["scoring"], "cv_folds": evaluation["cv_folds"],
                    "search_iterations_per_model": evaluation["search_iterations"],
                    "best_cv_roc_auc": evaluation["best_cv_roc_auc"],
                    "best_params": evaluation["best_params"]}, indent=2),
        encoding="utf-8",
    )
    print(table.to_string(index=False, float_format=lambda value: f"{value:.4f}"))

    save_confusion_matrices(results, output_dir)
    save_roc_curves(results, output_dir)
    save_accuracy_chart(table, output_dir)

    print(f"\nSaved results.csv and three PNG charts to {output_dir}")


if __name__ == "__main__":
    main()
