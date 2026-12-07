"""Download HIRA hospital basic lists. No fabricated records are generated."""
from __future__ import annotations

import json
import os
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
load_dotenv(ROOT / ".env")

BASE_URL = "https://apis.data.go.kr/B551182/hospInfoServicev2/getHospBasisList"
SERVICE_KEY = os.getenv("DATA_GO_KR_SERVICE_KEY", "").strip()
PAGE_SIZE = int(os.getenv("HIRA_PAGE_SIZE", "500"))
# HIRA 종별 코드: 01 상급종합병원, 11 종합병원
TARGET_TYPES = {"01": "상급종합병원", "11": "종합병원"}


def parse_items(payload: bytes) -> tuple[list[dict], int]:
    root = ET.fromstring(payload)
    code = root.findtext(".//header/resultCode", default="")
    message = root.findtext(".//header/resultMsg", default="")
    if code not in {"00", "000"}:
        raise RuntimeError(f"HIRA API error {code}: {message}")
    total = int(root.findtext(".//body/totalCount", default="0") or 0)
    items = []
    for item in root.findall(".//body/items/item"):
        items.append({child.tag: (child.text or "").strip() for child in item})
    return items, total


def fetch_type(code: str, label: str) -> list[dict]:
    all_items: list[dict] = []
    page = 1
    while True:
        response = requests.get(
            BASE_URL,
            params={
                "ServiceKey": SERVICE_KEY,
                "pageNo": page,
                "numOfRows": PAGE_SIZE,
                "clCd": code,
            },
            timeout=45,
        )
        if response.status_code >= 400:
            # 공공데이터포털은 인증/요청 오류도 XML 또는 HTML 본문으로 반환할 수 있어\n            # 상태 코드만 출력하지 않고 응답 내용을 함께 남긴다.\n            detail = response.text[:1200].replace("\\n", " ")\n            raise RuntimeError(f"HIRA HTTP {response.status_code}: {detail}")\n        items, total = parse_items(response.content)
        for row in items:
            row["collected_class_code"] = code
            row["collected_class_name"] = label
        all_items.extend(items)
        print(f"{label}: page {page}, {len(all_items)}/{total}")
        if not items or len(all_items) >= total:
            break
        page += 1
        time.sleep(0.15)
    return all_items


def main() -> None:
    if not SERVICE_KEY:
        raise SystemExit(
            "DATA_GO_KR_SERVICE_KEY가 없습니다. 공공데이터포털에서 HIRA 병원정보서비스 활용 신청 후 "
            "GitHub Actions secret 또는 로컬 .env에 인증키를 설정하세요."
        )
    rows: list[dict] = []
    for code, label in TARGET_TYPES.items():
        rows.extend(fetch_type(code, label))
    if not rows:
        raise SystemExit("API 응답에 의료기관 데이터가 없습니다. API 승인/키/호출량을 확인하세요.")

    df = pd.DataFrame(rows).drop_duplicates()
    csv_path = RAW / "hira_hospitals.csv"
    json_path = RAW / "hira_hospitals.json"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(df)} rows -> {csv_path}")


if __name__ == "__main__":
    main()
