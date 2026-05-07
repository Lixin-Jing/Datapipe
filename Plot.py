from pathlib import Path
import re
import pandas as pd
import matplotlib.pyplot as plt


PROJECT_DIR = Path("/Users/jing/PycharmProjects/Data-Processing")
CSV_DIR = PROJECT_DIR / "CSV"
GRAPH_DIR = PROJECT_DIR / "Graph"


def safe_filename(name):
    """
    Make a safe file name for saving plots.
    """
    name = str(name).strip()
    name = re.sub(r"[\\/:*?\"<>|]", "_", name)
    name = re.sub(r"\s+", "_", name)

    return name if name else "unknown_column"


def AutomatischPlot(path0, output_dir=None):
    """
    Plot every column in each CSV file under the input folder.
    """
    path0 = Path(path0).resolve()

    if output_dir is None:
        output_dir = GRAPH_DIR
    else:
        output_dir = Path(output_dir).resolve()

    output_dir.mkdir(parents=True, exist_ok=True)

    if not path0.exists():
        raise FileNotFoundError(f"CSV folder not found: {path0}")

    csv_files = list(path0.rglob("*.csv"))

    if not csv_files:
        print(f"[WARNING] No CSV files found in: {path0}")
        return

    print("=" * 80)
    print("Automatic plotting started")
    print(f"Input folder:  {path0}")
    print(f"Output folder: {output_dir}")
    print("=" * 80)

    success_count = 0
    error_count = 0

    for csv_path in csv_files:
        try:
            relative_parent = csv_path.parent.relative_to(path0)
            graph_folder = output_dir / relative_parent / csv_path.stem
            graph_folder.mkdir(parents=True, exist_ok=True)

            csv_data = pd.read_csv(csv_path)

            for column in csv_data.columns:
                x = csv_data[column]

                image_name = safe_filename(column) + ".jpg"
                image_path = graph_folder / image_name

                plt.figure(figsize=(10, 5))
                plt.xlabel("Samples")
                plt.ylabel(column)
                plt.title(column)
                plt.plot(x, linewidth=2.0)
                plt.tight_layout()
                plt.savefig(image_path, dpi=300)
                plt.close()

            success_count += 1
            print(f"[OK] Plotted: {csv_path} -> {graph_folder}")

        except Exception as error:
            error_count += 1
            print(f"[ERROR] Failed to plot: {csv_path}")
            print(f"        {error}")

    print("=" * 80)
    print("Automatic plotting finished")
    print(f"Successfully plotted CSV files: {success_count}")
    print(f"Errors:                       {error_count}")
    print("=" * 80)


def test_local_csv_plots(project_dir=PROJECT_DIR):
    """
    Test plotting with CSV files in the local project folder.
    """
    project_dir = Path(project_dir).resolve()
    csv_dir = project_dir / "CSV"
    graph_dir = project_dir / "Graph"

    print("=" * 80)
    print("Local plotting test started")
    print(f"Project folder: {project_dir}")
    print("=" * 80)

    if not project_dir.exists():
        print(f"[ERROR] Project folder not found: {project_dir}")
        return

    if not csv_dir.exists():
        print(f"[ERROR] CSV folder not found: {csv_dir}")
        return

    try:
        AutomatischPlot(csv_dir, output_dir=graph_dir)
        print("[OK] Local plotting test finished")

    except Exception as error:
        print("[ERROR] Local plotting test failed")
        print(f"        {error}")

    print("=" * 80)
    print("Local plotting test finished")
    print("=" * 80)


if __name__ == "__main__":
    test_local_csv_plots()




