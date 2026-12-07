"""Normalize available raw files and create regional summaries."""
from __future__ import annotations

from pathlib import Path
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

REGION_ALIASES = {
    "서울특별시": "서울", "서울특별시 ": "서울", "부산광역시": "부산",
    "대구광역시": "대구", "인천광역시": "인천", "광주광역시": "광주",
    "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종",
    "경기도": "경기", "강원특별자치도": "강원", "강원도": "강원",
    "충청북도": "충북", "충청남도": "충남", "전북특별자치도": "전북",
    "전라북도": "전북", "전라남도": "전남", "경상북도": "경북",
    "경상남도": "경남", "제주특별자치도": "제주",
}


def read_csv(path: Path) -> pd.DataFrame:
    for enc in ("utf-8-sig", "cp949", "utf-8"):
        try:
            return pd.read_csv(path, encoding=enc)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path)


def find_col(df: pd.DataFrame, candidates: list[str]) -> str | None:
    normalized = {re.sub(r"\s+", "", str(c)).lower(): c for c in df.columns}
    for candidate in candidates:
        key = re.sub(r"\s+", "", candidate).lower()
        if key in normalized:
            return normalized[key]
    for candidate in candidates:
        key = re.sub(r"\s+", "", candidate).lower()
        for norm, original in normalized.items():
            if key and key in norm:
                return original
    return None


def normalize_region(value) -> str | None:
    if pd.isna(value):
        return None
    text = str(value).strip()
    for full, short in REGION_ALIASES.items():
        if text.startswith(full):
            return short
    if text in set(REGION_ALIASES.values()):
        return text
    return text


def process_hira() -> pd.DataFrame:
    path = RAW / "hira_hospitals.csv"
    if not path.exists():
        return pd.DataFrame()
    df = read_csv(path)
    name = find_col(df, ["yadmNm", "요양기관명", "병원명"])
    address = find_col(df, ["addr", "주소"])
    if name:
        df["hospital_name"] = df[name]
    if address:
        df["address"] = df[address]
        df["region"] = df[address].map(normalize_region)
    if "collected_class_name" in df:
        df["hospital_class"] = df["collected_class_name"]
    df.to_csv(OUT / "hira_hospitals_clean.csv", index=False, encoding="utf-8-sig")
    return df


def process_staff() -> pd.DataFrame:
    candidates = [RAW / "mohw_medical_staff.csv", RAW / "mohw_hospital_staff.csv"]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        return pd.DataFrame()
    df = read_csv(path)
    region = find_col(df, ["시도", "지역", "지역명", "시도별"])
    year = find_col(df, ["연도", "년도"])
    if region:
        df["region"] = df[region].map(normalize_region)
    if year:
        df["year"] = pd.to_numeric(df[year], errors="coerce")
    df.to_csv(OUT / "medical_staff_clean.csv", index=False, encoding="utf-8-sig")
    return df


def process_population() -> pd.DataFrame:
    path = RAW / "kosis_population.csv"
    if not path.exists():
        return pd.DataFrame()
    df = read_csv(path)
    region = find_col(df, ["행정구역별", "시도", "지역", "지역명"])
    if region:
        df["region"] = df[region].map(normalize_region)
    df.to_csv(OUT / "population_clean.csv", index=False, encoding="utf-8-sig")
    return df


def main() -> None:
    hira = process_hira()
    staff = process_staff()
    population = process_population()
    print(f"HIRA hospitals: {len(hira)}")
    print(f"Medical staff rows: {len(staff)}")
    print(f"Population rows: {len(population)}")
    print("헬스맵 CSV는 원자료 열 구조를 확인한 뒤 별도 지표별 표준화가 필요합니다.")


if __name__ == "__main__":
    main()
