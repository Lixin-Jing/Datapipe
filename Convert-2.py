from pathlib import Path
import re
import numpy as np
import pandas as pd


# ============================================================
# Basic settings
# ============================================================

DATASET_NAMES = ["Luepschen2005", "Rotterdam1998"]
PROJECT_DIR = Path("/Users/jing/PycharmProjects/Data-Processing")

SUPPORTED_SUFFIXES = {
    ".txt",
    ".fpv",
    ".dta",
    ".ptl",
}

# Rules for each dataset and file type
DATA_CONFIG = {
    "Luepschen2005": {
        ".txt": {
            "columns": 6,
            "scale": {},
            "column_mode": "manual_luepschen_fpv",
        },
        ".fpv": {
            "columns": 6,
            "scale": {},
            "column_mode": "manual_luepschen_fpv",
        },
        ".dta": {
            "columns": 20,
            "scale": {
                0: 20,
                4: 100,
                5: 1 / 5,
                9: 1 / 10,
                10: 1 / 10,
            },
            "column_mode": "mapped",
            "template_comment_keyword": "Rampe1.dat",
            "variable_line": 50,
        },
    },

    "Rotterdam1998": {
        ".txt": {
            "columns": 6,
            "scale": {
                0: 60,
            },
            "column_mode": "manual_rotterdam_fpv",
            "time_line": 7,
        },
        ".fpv": {
            "columns": 6,
            "scale": {
                0: 60,
            },
            "column_mode": "manual_rotterdam_fpv",
            "time_line": 7,
        },
        ".ptl": {
            "columns": 13,
            "scale": {
                0: 20,
                4: 100,
                5: 1 / 5,
                9: 1 / 10,
                10: 1 / 10,
            },
            "column_mode": "mapped",
            "template_comment_keyword": "kom_T2C01.PTL",
            "variable_line": 32,
            "time_line": 30,
        },
        ".dta": {
            "columns": 12,
            "scale": {},
            "column_mode": "mapped",
            "template_comment_keyword": "kom_T2E01.DTA",
            "variable_line": 24,
            "time_line": 22,
        },
    },
}




def detect_dataset(file_path: Path):
    """
    Detect the dataset from the folder name.
    """
    parts = file_path.parts

    for dataset in DATASET_NAMES:
        if dataset in parts:
            return dataset

    return None


def find_project_root(path0: Path):
    """
    Find the folder that contains the variable description file.
    """
    path0 = path0.resolve()

    if path0.is_file():
        start = path0.parent
    else:
        start = path0

    for folder in [start] + list(start.parents):
        excel_path = folder / "variableNamesDescriptions.xlsx"
        if excel_path.exists():
            return folder

        data_excel_path = folder / "data" / "variableNamesDescriptions.xlsx"
        if data_excel_path.exists():
            return folder / "data"

    raise FileNotFoundError(
        "Cannot find variableNamesDescriptions.xlsx. "
        "Please place it in the input folder, a parent folder, or a data folder."
    )


def find_variable_excel(project_root: Path):
    """
    Locate the variable description Excel file.
    """
    candidates = [
        project_root / "variableNamesDescriptions.xlsx",
        project_root / "data" / "variableNamesDescriptions.xlsx",
    ]

    for path in candidates:
        if path.exists():
            return path

    matches = list(project_root.rglob("variableNamesDescriptions.xlsx"))

    if matches:
        return matches[0]

    raise FileNotFoundError("variableNamesDescriptions.xlsx not found.")


def read_numeric_file(file_path: Path):
    """
    Read all numeric values from a text-like data file.
    """
    data_list = []

    with open(file_path, "r", encoding="latin1") as f:
        for line in f:
            for value in line.split():
                try:
                    data_list.append(float(value))
                except ValueError:
                    continue

    return np.array(data_list, dtype=float)


def reshape_data(array: np.ndarray, columns: int, file_path: Path):
    """
    Reshape the raw values into a table.
    """
    if len(array) == 0:
        raise ValueError(f"No numeric data found in file: {file_path}")

    if len(array) % columns != 0:
        raise ValueError(
            f"Data length cannot be reshaped. "
            f"File: {file_path}, data length: {len(array)}, columns: {columns}"
        )

    return array.reshape(-1, columns)


def apply_scale(data: np.ndarray, scale_rules: dict):
    """
    Apply column-wise scaling.
    """
    for col_index, factor in scale_rules.items():
        if col_index < data.shape[1]:
            data[:, col_index] = data[:, col_index] * factor

    return data


def read_line(file_path: Path, line_number: int):
    """
    Read one line from a file. Line numbers start from 1.
    """
    if not file_path.exists():
        return ""

    with open(file_path, "r", encoding="latin1") as f:
        for current_line_number, line in enumerate(f, start=1):
            if current_line_number == line_number:
                return line.strip()

    return ""


def extract_date_from_line(line: str):
    """
    Extract a date and return it as YYYYMMDD.
    """
    match = re.search(r"(\d{2})[./-](\d{2})[./-](\d{4})", line)

    if not match:
        return None

    day, month, year = match.groups()
    return f"{year}{month}{day}"


def extract_time_from_line(line: str):
    """
    Extract a time and return it as HHMM.
    """
    match = re.search(r"(\d{1,2})[:.](\d{2})", line)

    if not match:
        return None

    hour, minute = match.groups()
    return f"{int(hour):02d}{minute}"




def find_comment_file(file_path: Path):
    """
    Find the matching comment file for a data file.
    """
    file_name = file_path.stem
    file_suffix = file_path.suffix

    possible_names = [
        f"kom_{file_name}{file_suffix}",
        f"kom_{file_name}{file_suffix.upper()}",
        f"kom_{file_name}{file_suffix.lower()}",
        f"KOM_{file_name}{file_suffix}",
        f"KOM_{file_name}{file_suffix.upper()}",
        f"KOM_{file_name}{file_suffix.lower()}",
    ]

    for possible_name in possible_names:
        candidate = file_path.parent / possible_name
        if candidate.exists():
            return candidate

    dataset = detect_dataset(file_path)

    if dataset is None:
        search_root = file_path.parent
    else:
        parts = file_path.parts
        dataset_index = parts.index(dataset)
        search_root = Path(*parts[:dataset_index + 1])

    all_files = list(search_root.rglob("*"))

    possible_names_lower = [name.lower() for name in possible_names]

    for candidate in all_files:
        if candidate.is_file() and candidate.name.lower() in possible_names_lower:
            return candidate

    return None


def find_template_comment_file(project_root: Path, dataset: str, keyword: str):
    """
    Find a template comment file used for variable names.
    """
    dataset_root = project_root / dataset

    if dataset_root.exists():
        matches = [
            path for path in dataset_root.rglob("*")
            if path.is_file() and path.name.lower() == keyword.lower()
        ]

        if matches:
            return matches[0]

    matches = [
        path for path in project_root.rglob("*")
        if path.is_file() and path.name.lower() == keyword.lower()
    ]

    if matches:
        return matches[0]

    return None



def load_variable_table(excel_path: Path):
    """
    Load the variable name table.
    """
    return pd.read_excel(excel_path, sheet_name="VariableNames")


def get_manual_columns(variable_table: pd.DataFrame, mode: str):
    """
    Build manually defined column names.
    """
    if mode == "manual_luepschen_fpv":
        return [
            str(variable_table.iloc[25, 0]) + " L/min",
            str(variable_table.iloc[24, 0]) + " L/min",
            str(variable_table.iloc[9, 0]) + " mmHg",
            str(variable_table.iloc[21, 0]) + " mL",
            str(variable_table.iloc[6, 0]),
            "Unknown_6",
        ]

    if mode == "manual_rotterdam_fpv":
        return [
            str(variable_table.iloc[24, 0]),
            str(variable_table.iloc[14, 0]),
            str(variable_table.iloc[9, 0]),
            str(variable_table.iloc[22, 0]),
            str(variable_table.iloc[21, 0]),
            str(variable_table.iloc[6, 0]),
        ]

    raise ValueError(f"Unknown manual column mode: {mode}")


def build_variable_dictionaries(variable_table: pd.DataFrame):
    """
    Build lookup tables from possible names to standard names.
    """
    dictionaries = []

    for i in range(1, min(9, len(variable_table.columns))):
        true_name_col = variable_table.columns[0]
        possible_name_col = variable_table.columns[i]

        temp = variable_table[[true_name_col, possible_name_col]].dropna()

        mapping = temp.set_index(possible_name_col)[true_name_col].to_dict()
        dictionaries.append(mapping)

    return dictionaries


def map_possible_names_to_true_names(possible_name_line: str, variable_table: pd.DataFrame):
    """
    Map short variable names to standard variable names.
    """
    dictionaries = build_variable_dictionaries(variable_table)

    true_names = []

    for possible_name in possible_name_line.split():
        found = False

        for dictionary in dictionaries:
            if possible_name in dictionary:
                true_names.append(dictionary[possible_name])
                found = True
                break

        if not found:
            true_names.append(possible_name)

    return true_names


def adjust_column_length(column_names, expected_columns):
    """
    Keep the number of column names consistent with the data.
    """
    column_names = list(column_names)

    if len(column_names) < expected_columns:
        for i in range(len(column_names), expected_columns):
            column_names.append(f"Unknown_{i + 1}")

    elif len(column_names) > expected_columns:
        column_names = column_names[:expected_columns]

    return column_names




def get_luepschen_date_prefix(project_root: Path):
    """
    Get the date prefix for Luepschen files.
    """
    template_file = find_template_comment_file(
        project_root=project_root,
        dataset="Luepschen2005",
        keyword="Rampe1.dat",
    )

    if template_file is None:
        return "unknown_date"

    line = read_line(template_file, 22)
    date_prefix = extract_date_from_line(line)

    if date_prefix is None:
        return "unknown_date"

    return date_prefix


def get_rotterdam_time_prefix(file_path: Path, time_line: int):
    """
    Get the time prefix for Rotterdam files.
    """
    comment_file = find_comment_file(file_path)

    if comment_file is None:
        return "unknown_time"

    line = read_line(comment_file, time_line)
    time_prefix = extract_time_from_line(line)

    if time_prefix is None:
        return "unknown_time"

    return time_prefix


def make_output_name(dataset: str, file_path: Path, project_root: Path, config: dict):
    """
    Create the output CSV file name.
    """
    file_name = file_path.stem
    file_suffix = file_path.suffix.lower().replace(".", "")

    if dataset == "Luepschen2005":
        prefix = get_luepschen_date_prefix(project_root)
    elif dataset == "Rotterdam1998":
        prefix = get_rotterdam_time_prefix(file_path, config.get("time_line", 22))
    else:
        prefix = "unknown"

    return f"{prefix}_{file_name}_{file_suffix}.csv"




def convert_one_file(file_path: Path, project_root: Path, output_dir: Path, variable_table: pd.DataFrame):
    """
    Convert one data file to CSV.
    """
    dataset = detect_dataset(file_path)

    if dataset is None:
        return False, f"Skipped, unknown dataset: {file_path}"

    suffix = file_path.suffix.lower()

    if suffix not in SUPPORTED_SUFFIXES:
        return False, f"Skipped, unsupported file type: {file_path}"

    if dataset == "Rotterdam1998" and file_path.name.lower().startswith("kom_"):
        return False, f"Skipped comment file: {file_path}"

    if dataset == "Rotterdam1998" and file_path.name.lower().startswith("k"):
        return False, f"Skipped comment file: {file_path}"

    dataset_config = DATA_CONFIG.get(dataset, {})
    config = dataset_config.get(suffix)

    if config is None:
        return False, f"Skipped, no config for {dataset} {suffix}: {file_path}"

    raw_array = read_numeric_file(file_path)

    data = reshape_data(raw_array, config["columns"], file_path)
    data = apply_scale(data, config["scale"])

    df = pd.DataFrame(data)
    df = df.replace(np.nan, "", regex=True)

    column_mode = config["column_mode"]

    if column_mode.startswith("manual"):
        column_names = get_manual_columns(variable_table, column_mode)

    elif column_mode == "mapped":
        template_keyword = config.get("template_comment_keyword")
        variable_line = config.get("variable_line")

        template_comment_file = find_template_comment_file(
            project_root=project_root,
            dataset=dataset,
            keyword=template_keyword,
        )

        if template_comment_file is None:
            column_names = [f"Unknown_{i + 1}" for i in range(config["columns"])]
        else:
            possible_name_line = read_line(template_comment_file, variable_line)
            column_names = map_possible_names_to_true_names(possible_name_line, variable_table)

    else:
        column_names = [f"Unknown_{i + 1}" for i in range(config["columns"])]

    column_names = adjust_column_length(column_names, config["columns"])
    df.columns = column_names

    output_name = make_output_name(dataset, file_path, project_root, config)
    output_path = output_dir / output_name

    df.to_csv(output_path, index=False)

    return True, f"Converted: {file_path} -> {output_path}"




def AutomatischConvert(path0, output_dir=None):
    """
    Convert all supported data files under the input folder.
    """
    path0 = Path(path0).resolve()

    if not path0.exists():
        raise FileNotFoundError(f"Input path does not exist: {path0}")

    project_root = find_project_root(path0)
    excel_path = find_variable_excel(project_root)
    variable_table = load_variable_table(excel_path)

    if output_dir is None:
        output_dir = project_root / "CSV"
    else:
        output_dir = Path(output_dir).resolve()

    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 80)
    print("Automatic data conversion started")
    print(f"Input path:   {path0}")
    print(f"Project root: {project_root}")
    print(f"Excel file:   {excel_path}")
    print(f"Output dir:   {output_dir}")
    print("=" * 80)

    success_count = 0
    skipped_count = 0
    error_count = 0

    for file_path in path0.rglob("*"):
        if not file_path.is_file():
            continue

        try:
            success, message = convert_one_file(
                file_path=file_path,
                project_root=project_root,
                output_dir=output_dir,
                variable_table=variable_table,
            )

            if success:
                success_count += 1
                print("[OK]", message)
            else:
                skipped_count += 1
                print("[SKIP]", message)

        except Exception as e:
            error_count += 1
            print("[ERROR]", file_path)
            print("       ", e)

    print("=" * 80)
    print("Automatic data conversion finished")
    print(f"Successfully converted: {success_count}")
    print(f"Skipped files:          {skipped_count}")
    print(f"Errors:                 {error_count}")
    print("=" * 80)


def test_local_datasets(project_dir=PROJECT_DIR):
    """
    Test the converter with local dataset folders.
    """
    project_dir = Path(project_dir).resolve()
    dataset_paths = [project_dir / dataset for dataset in DATASET_NAMES]

    print("=" * 80)
    print("Local dataset test started")
    print(f"Project folder: {project_dir}")
    print("=" * 80)

    if not project_dir.exists():
        print(f"[ERROR] Project folder not found: {project_dir}")
        return

    for dataset_path in dataset_paths:
        if not dataset_path.exists():
            print(f"[MISSING] Dataset folder not found: {dataset_path}")
            continue

        if not dataset_path.is_dir():
            print(f"[SKIP] Not a folder: {dataset_path}")
            continue

        output_dir = project_dir / "CSV" / dataset_path.name

        try:
            print(f"[TEST] Converting dataset: {dataset_path.name}")
            AutomatischConvert(dataset_path, output_dir=output_dir)
            print(f"[OK] Test finished for {dataset_path.name}")

        except Exception as error:
            print(f"[ERROR] Test failed for {dataset_path.name}")
            print(f"        {error}")

    print("=" * 80)
    print("Local dataset test finished")
    print("=" * 80)


if __name__ == "__main__":
    test_local_datasets()