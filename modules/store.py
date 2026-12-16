"""Loading, saving and checking the CAREWISE challenge records (a simple CSV file)."""
from __future__ import annotations

import io
import shutil
from datetime import date
from pathlib import Path

import pandas as pd

from modules.schema import COLUMNS, DONE_STATUSES, SEVERITIES, STATUSES

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "challenges.csv"
SAMPLE_FILE = ROOT / "sample_data" / "CAREWISE_Educator_Challenges_1000.csv"
NUMERIC = ["days_to_resolve", "satisfaction", "stress_level", "weekly_work_hours"]


class DataProblem(Exception):
    """A problem with the data file, explained in plain words."""


def _read_csv(source) -> pd.DataFrame:
    df = pd.read_csv(source, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df.columns = [str(c).strip() for c in df.columns]
    return df


def ensure_data_file() -> None:
    """First run: copy the 1,000-row sample so the dashboard has data to show."""
    if DATA_FILE.exists() and DATA_FILE.stat().st_size > 0:
        return
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if SAMPLE_FILE.exists():
        shutil.copyfile(SAMPLE_FILE, DATA_FILE)
    else:
        from modules.synthetic import generate
        generate().to_csv(DATA_FILE, index=False)


def load() -> pd.DataFrame:
    ensure_data_file()
    try:
        df = _read_csv(DATA_FILE)
    except PermissionError as e:
        raise DataProblem(
            "The data file is open in another program (often Excel). Close "
            f"'{DATA_FILE.name}' and refresh this page.") from e
    except Exception as e:  # noqa: BLE001
        raise DataProblem(f"Could not read {DATA_FILE}. Use 'Reset to sample data' on the Data tab. ({e})") from e
    missing = [c for c in COLUMNS if c not in df.columns]
    for c in missing:
        df[c] = ""
    return df[COLUMNS]


def save(df: pd.DataFrame) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    try:
        df[COLUMNS].to_csv(tmp, index=False, encoding="utf-8")
        tmp.replace(DATA_FILE)
    except PermissionError as e:
        raise DataProblem(
            f"Could not save. '{DATA_FILE.name}' is probably open in Excel. Close it and try again.") from e


def reset_to_sample() -> None:
    if DATA_FILE.exists():
        DATA_FILE.unlink()
    ensure_data_file()


def next_id(df: pd.DataFrame) -> str:
    nums = pd.to_numeric(df["challenge_id"].str.extract(r"(\d+)$")[0], errors="coerce")
    n = int(nums.max()) + 1 if nums.notna().any() else 1
    return f"CW-{n:05d}"


def add_record(df: pd.DataFrame, rec: dict) -> tuple[pd.DataFrame, str]:
    new_id = next_id(df)
    row = {c: "" for c in COLUMNS}
    row.update({k: ("" if v is None else str(v)) for k, v in rec.items()})
    row["challenge_id"] = new_id
    row["last_updated"] = date.today().isoformat()
    out = pd.concat([df, pd.DataFrame([row])[COLUMNS]], ignore_index=True)
    return out, new_id


def update_record(df: pd.DataFrame, challenge_id: str, changes: dict) -> pd.DataFrame:
    idx = df.index[df["challenge_id"] == challenge_id]
    if len(idx) == 0:
        raise DataProblem(f"Challenge {challenge_id} was not found.")
    i = idx[0]
    for k, v in changes.items():
        df.at[i, k] = "" if v is None else str(v)
    status = df.at[i, "status"]
    if status in DONE_STATUSES:
        if not df.at[i, "resolution_date"]:
            df.at[i, "resolution_date"] = date.today().isoformat()
        try:
            d = (date.fromisoformat(df.at[i, "resolution_date"]) - date.fromisoformat(df.at[i, "logged_date"])).days
            df.at[i, "days_to_resolve"] = str(max(0, d))
        except ValueError:
            pass
    else:
        df.at[i, "resolution_date"] = ""
        df.at[i, "days_to_resolve"] = ""
        df.at[i, "satisfaction"] = ""
    df.at[i, "last_updated"] = date.today().isoformat()
    return df


def for_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Typed copy for charts: real dates and numbers."""
    a = df.copy()
    for c in NUMERIC:
        a[c] = pd.to_numeric(a[c], errors="coerce")
    for c in ["logged_date", "resolution_date", "last_updated"]:
        a[c] = pd.to_datetime(a[c], errors="coerce")
    a = a[a["logged_date"].notna()]
    a["month"] = a["logged_date"].dt.to_period("M").dt.to_timestamp()
    a["severity"] = pd.Categorical(a["severity"], categories=SEVERITIES, ordered=True)
    return a


def read_upload(uploaded) -> pd.DataFrame:
    """Read a CSV or Excel file a user uploads and check it has the needed columns."""
    name = (uploaded.name or "").lower()
    raw = uploaded.getvalue()
    try:
        if name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(raw), dtype=str).fillna("")
            df.columns = [str(c).strip() for c in df.columns]
        else:
            df = _read_csv(io.BytesIO(raw))
    except Exception as e:  # noqa: BLE001
        raise DataProblem(f"Could not open this file. Is it a real CSV or Excel file? ({e})") from e
    must = ["logged_date", "category", "severity", "status"]
    missing = [c for c in must if c not in df.columns]
    if missing:
        raise DataProblem("This file is missing these columns: " + ", ".join(missing)
                          + ". Download the template on this tab to see the right column names.")
    bad_status = sorted(set(df["status"]) - set(STATUSES))
    if bad_status:
        raise DataProblem("Unknown status values: " + ", ".join(map(str, bad_status[:5]))
                          + ". Allowed: " + ", ".join(STATUSES))
    bad_dates = pd.to_datetime(df["logged_date"], errors="coerce").isna().sum()
    if bad_dates:
        raise DataProblem(f"{bad_dates} rows have a logged_date that is not a date. Use the format YYYY-MM-DD.")
    for c in COLUMNS:
        if c not in df.columns:
            df[c] = ""
    if (df["challenge_id"] == "").any():
        df.loc[df["challenge_id"] == "", "challenge_id"] = [
            f"UP-{i:05d}" for i in range(1, int((df["challenge_id"] == "").sum()) + 1)]
    return df[COLUMNS]


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    a = for_analysis(df)[COLUMNS]
    for c in ["logged_date", "resolution_date", "last_updated"]:
        a[c] = a[c].dt.date
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        a.to_excel(xw, sheet_name="Challenges", index=False)
        ws = xw.sheets["Challenges"]
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            width = max(len(str(col[0].value)), *(len(str(c.value or "")) for c in col[1:200]))
            ws.column_dimensions[col[0].column_letter].width = min(45, width + 2)
    return buf.getvalue()
