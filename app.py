from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"

st.set_page_config(page_title="국내 대학병원 의료자원 불균형 분석", page_icon="🏥", layout="wide")
st.title("국내 대학병원 지역별 의료자원 불균형 분석")
st.caption("HIRA · 국립중앙의료원 헬스맵 · 보건복지부 · KOSIS | 데이터 출처 및 기준일을 확인하며 분석합니다.")

def load(path: Path):
    if not path.exists():
        return pd.DataFrame()
    for enc in ("utf-8-sig", "cp949", "utf-8"):
        try:
            return pd.read_csv(path, encoding=enc)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path)

hira = load(PROC / "hira_hospitals_clean.csv")
if hira.empty:
    hira = load(RAW / "hira_hospitals.csv")
staff = load(PROC / "medical_staff_clean.csv")
population = load(PROC / "population_clean.csv")
resource_detail = load(RAW / "hospital_resource_detail.csv")
hospital_master = load(RAW / "hospital_master.csv")

if hira.empty and staff.empty and population.empty:
    st.info("아직 원자료가 수집되지 않았습니다. GitHub Actions secret에 HIRA API 키를 등록한 뒤 수집 워크플로를 실행하고, 보건복지부·헬스맵·KOSIS 원자료를 data/raw 폴더에 추가하세요.")
    st.markdown("""
    **필수 설정**
    1. GitHub 저장소 Settings → Secrets and variables → Actions
    2. `DATA_GO_KR_SERVICE_KEY` secret 등록
    3. Actions → Monthly medical resource data update → Run workflow
    4. 보건복지부 CSV, 헬스맵 ZIP/CSV, KOSIS 인구 CSV를 `data/raw/`에 추가
    """)
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("HIRA 수집 기관 수", f"{len(hira):,}" if not hira.empty else "미수집")
c2.metric("의료인력 통계 행", f"{len(staff):,}" if not staff.empty else "미수집")
c3.metric("인구 통계 행", f"{len(population):,}" if not population.empty else "미수집")

st.subheader("1. 의료기관 분포")
if not hira.empty:
    region_col = "region" if "region" in hira.columns else None
    class_col = "hospital_class" if "hospital_class" in hira.columns else "collected_class_name" if "collected_class_name" in hira.columns else None
    if region_col and hira[region_col].notna().any():
        counts = hira.groupby(region_col).size().reset_index(name="기관 수").sort_values("기관 수", ascending=False)
        st.plotly_chart(px.bar(counts, x="region", y="기관 수", title="지역별 HIRA 수집 의료기관 수"), use_container_width=True)
    else:
        st.warning("기관 주소에서 시도명을 추출할 수 없어 지역별 차트를 표시하지 못했습니다.")
    if class_col:
        classes = hira[class_col].value_counts().rename_axis("기관 종별").reset_index(name="기관 수")
        st.plotly_chart(px.pie(classes, names="기관 종별", values="기관 수", title="수집 기관 종별 구성"), use_container_width=True)
    st.dataframe(hira.head(100), use_container_width=True, hide_index=True)
else:
    st.warning("HIRA 병원 목록이 아직 없습니다.")

st.subheader("2. 지역별 의료인력")
if not staff.empty:
    st.dataframe(staff, use_container_width=True, hide_index=True)
    st.caption("보건복지부 시도별 통계는 대학병원 종사자만의 수치가 아니라 해당 통계의 집계대상 의료기관 전체 인력일 수 있습니다.")
else:
    st.info("보건복지부 의료인력 CSV를 data/raw/mohw_medical_staff.csv로 추가하면 표시됩니다.")

st.subheader("3. 인구 대비 의료자원")
if not population.empty:
    st.dataframe(population, use_container_width=True, hide_index=True)
    st.caption("KOSIS 원자료의 지역·연도·인구 열을 확인한 뒤 의료인력 데이터와 결합해야 인구 대비 지표를 산출할 수 있습니다.")
else:
    st.info("KOSIS 인구 CSV를 data/raw/kosis_population.csv로 추가하면 표시됩니다.")

st.subheader("4. 병원별 의료자원 상세 비교")
if not resource_detail.empty:
    numeric_candidates = ["licensed_beds", "icu_beds", "doctors", "specialists", "nurses", "ct_units", "mri_units", "pet_units", "operating_rooms"]
    available_metrics = [c for c in numeric_candidates if c in resource_detail.columns]
    if available_metrics:
        metric = st.selectbox("비교 지표", available_metrics)
        chart_data = resource_detail.copy()
        chart_data[metric] = pd.to_numeric(chart_data[metric], errors="coerce")
        chart_data = chart_data.dropna(subset=[metric]).sort_values(metric, ascending=False)
        st.plotly_chart(px.bar(chart_data, x="hospital_name", y=metric, color="region" if "region" in chart_data.columns else None, title=f"병원별 {metric}"), use_container_width=True)
    st.dataframe(resource_detail, use_container_width=True, hide_index=True)
else:
    st.info("병원별 병상·인력·장비 데이터가 아직 없습니다. hospital_resource_detail_template.csv의 열 구조에 맞춰 원자료를 hospital_resource_detail.csv로 추가하세요.")

if not hospital_master.empty:
    st.subheader("5. 분석 대상 병원 마스터")
    st.dataframe(hospital_master, use_container_width=True, hide_index=True)
else:
    st.caption("대학병원 여부는 병원명만으로 자동 추정하지 않습니다. 공식 근거를 확인한 hospital_master.csv를 추가해 분석 모집단을 확정하세요.")

st.subheader("6. 원자료 및 해석 유의사항")
st.markdown("""
- **대학병원과 상급종합병원은 동일한 모집단이 아닙니다.** 분석 대상 병원 목록을 명시적으로 확정해야 합니다.
- 시도 전체 의료인력 수와 특정 대학병원 인력 수는 모집단이 다르므로 구분해 제시합니다.
- 병상·장비·전문의 수는 기관별 HIRA 상세정보 원자료가 확보된 항목만 분석합니다.
- 연도·기준일·집계 단위가 다른 데이터는 임의로 합산하지 않습니다.
""")
