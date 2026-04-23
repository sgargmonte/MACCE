import uuid
import hashlib
from datetime import datetime
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

BASE_RESULTS_DIR = Path("results")
BASE_RESULTS_DIR.mkdir(exist_ok=True)

RED_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")


def _hash_mrn(mrn: str) -> str:
    return hashlib.sha256(mrn.encode("utf-8")).hexdigest()[:12]


def _append_excel(row: dict, path: Path):
    """Append a row to Excel or create file if it doesn't exist."""
    df_new = pd.DataFrame([row])

    if path.exists():
        df_existing = pd.read_excel(path)
        df_all = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df_all = df_new

    df_all.to_excel(path, index=False)


def _apply_stroke_formatting(path: Path):
    wb = load_workbook(path)
    ws = wb.active

    header = {cell.value: idx + 1 for idx, cell in enumerate(ws[1])}
    stroke_col = header.get("stroke")

    if stroke_col:
        for row in range(2, ws.max_row + 1):
            if ws.cell(row=row, column=stroke_col).value is True:
                for col in range(1, ws.max_column + 1):
                    ws.cell(row=row, column=col).fill = RED_FILL

    wb.save(path)


def save_run(
    result: dict,
    mrn: str | None = None,
    input_text: str | None = None,
    run_name: str | None = None,
):
    run_id = str(uuid.uuid4())
    ts = datetime.utcnow().isoformat()

    run_name = run_name or "default_run"
    run_dir = BASE_RESULTS_DIR / run_name
    run_dir.mkdir(exist_ok=True)

    mrn_raw = mrn or ""
    mrn_deid = _hash_mrn(mrn) if mrn else ""

    evidence_str = " || ".join(result.get("evidence", []))
    location_str = " || ".join(result.get("location", []))

    # -----------------------
    # FULL (PHI)
    # -----------------------
    full_row = {
        "run_id": run_id,
        "run_timestamp": ts,
        "mrn_raw": mrn_raw,
        "mrn_deid": mrn_deid,
        "text": input_text or "",
        "stroke": result["stroke"],
        "evidence_count": result["evidence_count"],
        "evidence": evidence_str,
        "location": location_str,
        "method": result["method"],
    }

    full_path = run_dir / f"{run_name}_FULL.xlsx"
    _append_excel(full_row, full_path)
    _apply_stroke_formatting(full_path)

    # -----------------------
    # DE-IDENTIFIED
    # -----------------------
    deid_row = {
        "run_id": run_id,
        "mrn_deid": mrn_deid,
        "stroke": result["stroke"],
        "evidence_count": result["evidence_count"],
        "evidence": evidence_str,
        "location": location_str,
        "method": result["method"],
    }

    deid_path = run_dir / f"{run_name}_DEID.xlsx"
    _append_excel(deid_row, deid_path)
    _apply_stroke_formatting(deid_path)

    return full_path, deid_path
