from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, r2_score
    from sklearn.model_selection import train_test_split
except ImportError:
    RandomForestRegressor = None
    LinearRegression = None
    mean_absolute_error = None
    r2_score = None
    train_test_split = None


PROJECT_DIR = Path("/Users/jing/PycharmProjects/Data-Processing")
CSV_DIR = PROJECT_DIR / "CSV"
GRAPH_DIR = PROJECT_DIR / "Graph"
ML_DIR = PROJECT_DIR / "ML_Results"


def safe_filename(name):
    """
    Make a safe file name for saving plots.
    """
    name = str(name).strip()
    name = re.sub(r"[\\/:*?\"<>|]", "_", name)
    name = re.sub(r"\s+", "_", name)

    return name if name else "unknown_column"


# === ML helper functions and first ML task ===

def normalize_column_name(name):
    """
    Normalize a column name for flexible matching.
    """
    name = str(name).lower()
    name = re.sub(r"[^a-z0-9]+", "", name)
    return name


def find_matching_column(columns, keywords):
    """
    Find the first column whose normalized name contains one of the keywords.
    """
    normalized_columns = {
        column: normalize_column_name(column)
        for column in columns
    }

    normalized_keywords = [normalize_column_name(keyword) for keyword in keywords]

    for column, normalized_column in normalized_columns.items():
        for keyword in normalized_keywords:
            if keyword and keyword in normalized_column:
                return column

    return None


def find_pressure_volume_columns(csv_data):
    """
    Find pressure-volume variables in one CSV file.
    """
    columns = csv_data.columns

    feature_candidates = {
        "p_pip": ["p_pip", "pip", "peakinspiratorypressure", "peakinsppressure"],
        "p_peep": ["p_peep", "peep", "positiveendexpiratorypressure"],
        "p_dp": ["p_dp", "drivingpressure", "deltapressure", "pressuredifference"],
    }

    target_candidates = {
        "V_tidal_insp": ["v_tidal_insp", "tidalinsp", "inspiratorytidalvolume", "vtidalinsp"],
        "V_tidal_exp": ["v_tidal_exp", "tidalexp", "expiratorytidalvolume", "vtidalexp"],
        "C_rs": ["c_rs", "compliance", "respiratorysystemcompliance", "respiratorycompliance"],
    }

    features = {}
    targets = {}

    for variable_name, keywords in feature_candidates.items():
        column = find_matching_column(columns, keywords)
        if column is not None:
            features[variable_name] = column

    for variable_name, keywords in target_candidates.items():
        column = find_matching_column(columns, keywords)
        if column is not None:
            targets[variable_name] = column

    return features, targets


def clean_ml_dataframe(csv_data, feature_columns, target_column):
    """
    Keep only numeric rows needed for one regression task.
    """
    selected_columns = list(feature_columns) + [target_column]
    data = csv_data[selected_columns].copy()

    for column in selected_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data = data.replace([np.inf, -np.inf], np.nan)
    data = data.dropna()

    return data


def plot_prediction_result(y_true, y_pred, title, output_path):
    """
    Save a measured-vs-predicted scatter plot.
    """
    plt.figure(figsize=(6, 6))
    plt.scatter(y_true, y_pred, alpha=0.7)

    min_value = min(np.min(y_true), np.min(y_pred))
    max_value = max(np.max(y_true), np.max(y_pred))
    plt.plot([min_value, max_value], [min_value, max_value], linestyle="--")

    plt.xlabel("Measured value")
    plt.ylabel("Predicted value")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def analyze_pressure_volume_relationship(path0=CSV_DIR, output_dir=ML_DIR / "Pressure_Volume"):
    """
    First ML task: explore pressure-volume relationships.

    The model tries to predict tidal volume or respiratory compliance
    from available airway pressure variables.
    """
    if RandomForestRegressor is None:
        raise ImportError(
            "scikit-learn is required for this ML task. "
            "Install it with: pip install scikit-learn"
        )

    path0 = Path(path0).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    if not path0.exists():
        raise FileNotFoundError(f"CSV folder not found: {path0}")

    csv_files = list(path0.rglob("*.csv"))

    if not csv_files:
        print(f"[WARNING] No CSV files found in: {path0}")
        return

    print("=" * 80)
    print("Pressure-volume ML analysis started")
    print(f"Input folder:  {path0}")
    print(f"Output folder: {output_dir}")
    print("=" * 80)

    summary_rows = []
    success_count = 0
    skipped_count = 0
    error_count = 0

    for csv_path in csv_files:
        try:
            csv_data = pd.read_csv(csv_path)
            features, targets = find_pressure_volume_columns(csv_data)

            if len(features) < 2:
                skipped_count += 1
                print(f"[SKIP] Not enough pressure variables: {csv_path}")
                continue

            if not targets:
                skipped_count += 1
                print(f"[SKIP] No pressure-volume target found: {csv_path}")
                continue

            relative_parent = csv_path.parent.relative_to(path0)
            file_output_dir = output_dir / relative_parent / csv_path.stem
            file_output_dir.mkdir(parents=True, exist_ok=True)

            feature_names = list(features.keys())
            feature_columns = [features[name] for name in feature_names]

            for target_name, target_column in targets.items():
                data = clean_ml_dataframe(csv_data, feature_columns, target_column)

                if len(data) < 20:
                    skipped_count += 1
                    print(f"[SKIP] Not enough numeric rows for {target_name}: {csv_path}")
                    continue

                X = data[feature_columns]
                y = data[target_column]

                if len(data) >= 50:
                    X_train, X_test, y_train, y_test = train_test_split(
                        X,
                        y,
                        test_size=0.25,
                        random_state=42,
                    )
                else:
                    X_train, X_test, y_train, y_test = X, X, y, y

                model = RandomForestRegressor(
                    n_estimators=200,
                    random_state=42,
                    min_samples_leaf=3,
                )
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)

                mae = mean_absolute_error(y_test, y_pred)
                r2 = r2_score(y_test, y_pred)

                result_prefix = safe_filename(target_name)
                prediction_plot_path = file_output_dir / f"{result_prefix}_prediction.jpg"
                plot_prediction_result(
                    y_true=y_test.to_numpy(),
                    y_pred=y_pred,
                    title=f"Pressure variables -> {target_name}",
                    output_path=prediction_plot_path,
                )

                importance_table = pd.DataFrame({
                    "feature_name": feature_names,
                    "csv_column": feature_columns,
                    "importance": model.feature_importances_,
                }).sort_values("importance", ascending=False)

                importance_path = file_output_dir / f"{result_prefix}_feature_importance.csv"
                importance_table.to_csv(importance_path, index=False)

                summary_rows.append({
                    "csv_file": str(csv_path),
                    "target": target_name,
                    "target_column": target_column,
                    "features": ", ".join(feature_names),
                    "rows_used": len(data),
                    "MAE": mae,
                    "R2": r2,
                    "prediction_plot": str(prediction_plot_path),
                    "feature_importance": str(importance_path),
                })

                success_count += 1
                print(f"[OK] {csv_path.name}: pressure variables -> {target_name}, R2={r2:.3f}, MAE={mae:.3f}")

        except Exception as error:
            error_count += 1
            print(f"[ERROR] Failed ML analysis: {csv_path}")
            print(f"        {error}")

    summary_path = output_dir / "pressure_volume_summary.csv"
    pd.DataFrame(summary_rows).to_csv(summary_path, index=False)

    print("=" * 80)
    print("Pressure-volume ML analysis finished")
    print(f"Successful tasks: {success_count}")
    print(f"Skipped tasks:    {skipped_count}")
    print(f"Errors:           {error_count}")
    print(f"Summary file:     {summary_path}")
    print("=" * 80)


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


# === ML test function ===

def test_pressure_volume_ml(project_dir=PROJECT_DIR):
    """
    Test the first ML task with local CSV files.
    """
    project_dir = Path(project_dir).resolve()
    csv_dir = project_dir / "CSV"
    ml_dir = project_dir / "ML_Results" / "Pressure_Volume"

    print("=" * 80)
    print("Local pressure-volume ML test started")
    print(f"Project folder: {project_dir}")
    print("=" * 80)

    if not project_dir.exists():
        print(f"[ERROR] Project folder not found: {project_dir}")
        return

    if not csv_dir.exists():
        print(f"[ERROR] CSV folder not found: {csv_dir}")
        return

    try:
        analyze_pressure_volume_relationship(csv_dir, output_dir=ml_dir)
        print("[OK] Local pressure-volume ML test finished")

    except Exception as error:
        print("[ERROR] Local pressure-volume ML test failed")
        print(f"        {error}")

    print("=" * 80)
    print("Local pressure-volume ML test finished")
    print("=" * 80)


if __name__ == "__main__":
    test_local_csv_plots()
    test_pressure_volume_ml()




