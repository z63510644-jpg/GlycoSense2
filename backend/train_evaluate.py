from __future__ import annotations
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay
from app.ml_model import evaluate_models

def main():
    parser=argparse.ArgumentParser(description="Compare five classifiers on one shared holdout set.")
    parser.add_argument("--output-dir",default="artifacts")
    args=parser.parse_args()
    out=Path(args.output_dir).resolve()
    out.mkdir(parents=True,exist_ok=True)
    evaluation=evaluate_models()
    results=evaluation["results"]
    rows=[{"model":name,**item["metrics"]} for name,item in results.items()]
    table=pd.DataFrame(rows)
    table.to_csv(out/"results.csv",index=False)
    print("\nModel comparison — shared stratified 80/20 holdout")
    print(table.to_string(index=False,float_format=lambda v:f"{v:.4f}"))

    names=list(results)
    fig,axes=plt.subplots(2,3,figsize=(14,9))
    for ax,name in zip(axes.flat,names):
        cm=pd.DataFrame(results[name]["confusion_matrix"]["matrix"]).to_numpy()
        ConfusionMatrixDisplay(cm,display_labels=["Class 0","Class 1"]).plot(ax=ax,colorbar=False,values_format="d")
        ax.set_title(name)
    for ax in axes.flat[len(names):]:
        ax.axis("off")
    fig.suptitle("Confusion Matrices — Shared Holdout Test Set")
    fig.tight_layout()
    fig.savefig(out/"confusion_matrix.png",dpi=180,bbox_inches="tight")
    plt.close(fig)

    fig,ax=plt.subplots(figsize=(9,7))
    for name,item in results.items():
        roc=item["roc_curve_points"]
        auc=item["metrics"]["roc_auc"]
        ax.plot(roc["fpr"],roc["tpr"],label=f"{name} (AUC={auc:.3f})")
    ax.plot([0,1],[0,1],"--",label="Chance")
    ax.set(xlabel="False Positive Rate",ylabel="True Positive Rate",title="ROC Curves — Shared Holdout Test Set",xlim=(0,1),ylim=(0,1.02))
    ax.legend(loc="lower right"); ax.grid(alpha=.25)
    fig.tight_layout(); fig.savefig(out/"roc_curves.png",dpi=180,bbox_inches="tight"); plt.close(fig)

    fig,ax=plt.subplots(figsize=(10,6))
    ax.bar(table["model"],table["accuracy"])
    ax.set(ylabel="Accuracy",title="Accuracy Comparison — Shared Holdout Test Set",ylim=(0,1))
    ax.tick_params(axis="x",rotation=20); ax.grid(axis="y",alpha=.25)
    fig.tight_layout(); fig.savefig(out/"accuracy_bar.png",dpi=180,bbox_inches="tight"); plt.close(fig)
    print(f"\nSaved results.csv and three PNG charts to {out}")

if __name__=="__main__":
    main()
