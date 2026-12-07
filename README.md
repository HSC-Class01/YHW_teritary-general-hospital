# 국내 대학병원 지역별 의료자원 불균형 분석

국내 대학병원 및 상급종합병원의 분포와 지역 의료자원 격차를 수집·분석하고 Streamlit 대시보드로 시각화하는 프로젝트입니다.

> **분석 범위 주의:** 상급종합병원은 대학병원과 완전히 같은 개념이 아닙니다. 기본 수집기는 HIRA의 상급종합병원·종합병원 목록을 수집하며, 대학병원만의 분석은 별도 검증된 병원 마스터 목록을 적용해야 합니다. 종합병원 전체를 대학병원으로 간주하지 않습니다.

## 데이터 출처

| 출처 | 수집 항목 | 수집 방식 |
|---|---|---|
| 건강보험심사평가원 병원정보서비스 | 기관명, 주소, 전화, 종별, 좌표 등 공개 기본정보 | 공공데이터포털 API |
| 건강보험심사평가원 의료기관별상세정보서비스 | 병상·시설·장비·진료과목·간호등급·전문의 등 | API 키 및 기관별 ykiho 필요 |
| 국립중앙의료원 헬스맵 | 의료기관 위치, 의료자원·의료이용, 취약지·유출입 지표 | 공공데이터포털 ZIP 원자료 |
| 보건복지부 | 시도별 의료기관 종사 의료인력 | CSV 원자료 |
| KOSIS | 시도/시군구 인구, 연령별 인구 | 통계표 API 또는 CSV |

공식 출처:
- HIRA 병원정보서비스: https://www.data.go.kr/data/15001698/openapi.do
- HIRA 의료기관별상세정보서비스: https://www.data.go.kr/data/15001699/openapi.do
- HIRA 보건의료빅데이터개방시스템: https://opendata.hira.or.kr/
- 국립중앙의료원 헬스맵 데이터: https://www.data.go.kr/data/15154171/fileData.do
- 보건복지부 의료기관 종사 의료인력 수: https://www.data.go.kr/data/15159297/fileData.do
- 보건복지부 병원 종사 의료인력(2015~2023): https://www.data.go.kr/data/15127873/fileData.do
- KOSIS: https://kosis.kr/

## 빠른 시작

1. Python 3.11 이상 설치
2. `pip install -r requirements.txt`
3. `.env.example`을 참고해 환경변수 설정
4. `python -m src.collect` 실행
5. 필요한 공개 CSV/ZIP 파일을 `data/raw/`에 저장
6. `python -m src.process` 실행
7. `streamlit run app.py` 실행

HIRA API 키는 공공데이터포털에서 발급받아 `DATA_GO_KR_SERVICE_KEY` GitHub Actions secret으로 등록합니다. KOSIS API를 사용할 경우 `KOSIS_API_KEY`, `KOSIS_ORG_ID`, `KOSIS_TBL_ID`도 등록합니다. 키를 코드나 저장소에 직접 올리지 마세요.

## 데이터 파일 규칙

원자료는 `data/raw/`에 보관합니다. 아래 파일명으로 두면 자동 인식합니다.

- `mohw_medical_staff.csv` — 보건복지부 시도별 의료기관 종사 의료인력
- `healthmap_*.csv` — 헬스맵 ZIP에서 추출한 CSV 파일
- `kosis_population.csv` — KOSIS 인구 통계 CSV
- HIRA 수집 결과는 `hira_hospitals.csv`, `hira_hospitals.json`

원자료의 열 이름과 기준연도는 데이터셋마다 다를 수 있으므로, 분석 전 원본 메타데이터와 기준일을 확인해야 합니다.

## 분석 지표

- 지역별 상급종합병원·종합병원 수
- 지역별 의료기관 종사 의사·간호사 수
- 인구 1,000명당 의료인력
- 인구 1,000명당 병상 수(병상 데이터가 확보된 경우)
- 수도권/비수도권 공급 비중
- 헬스맵 기반 의료이용 유출입 및 의료취약지 지표(해당 파일이 확보된 경우)

**주의:** 시도 전체 의료기관 의료인력 통계는 대학병원에 종사하는 인력만을 뜻하지 않습니다. 병원별 HIRA 상세정보와 지역 전체 통계를 별도 지표로 표시합니다. 서로 다른 모집단을 합산하거나 직접 동일선상에서 비교하지 않습니다.

## 자동 업데이트

GitHub Actions는 매월 1일(UTC 00:30)에 HIRA 병원 기본목록을 갱신합니다. 원자료 제공기관의 공개 주기와 API 키 상태에 따라 최신성이 달라집니다. 자동화가 성공했다고 해서 모든 외부 데이터셋이 갱신된 것은 아닙니다.

## 프로젝트 상태

초기 스캐폴드입니다. API 키와 추가 원자료가 연결되기 전까지 실제 데이터 행은 생성되지 않으며 대시보드는 데이터 미수집 상태를 안내합니다.


## 대시보드 실행 및 배포

### 로컬 실행
```bash
pip install -r requirements.txt
streamlit run app.py
```

### 웹 대시보드 배포
현재 대시보드는 Streamlit 앱으로 구성되어 있습니다. 공개 URL로 운영하려면 Streamlit Community Cloud에서 이 GitHub 저장소를 연결하고 Main file path를 `app.py`로 지정합니다. 배포 환경의 Secrets에 필요한 API 키를 등록합니다. GitHub Actions는 원자료 수집·가공을 담당하고, Streamlit은 저장소의 처리 결과를 시각화합니다.

## 최초 수집을 위해 필요한 사용자 설정

GitHub 저장소에서 **Settings → Secrets and variables → Actions → New repository secret**을 선택하고 다음 항목을 등록합니다.

- Name: `DATA_GO_KR_SERVICE_KEY`
- Secret: 공공데이터포털에서 발급받은 HIRA 병원정보서비스 인증키

그 다음 **Actions → Monthly medical resource data update → Run workflow**를 실행합니다. 인증키를 채팅이나 코드에 붙여 넣지 말고 GitHub Secret에만 저장하세요.

HIRA 의료기관별 상세정보 API는 기관별 암호화 요양기호(ykiho)를 사용하며, 병상·시설·장비·전문의·간호등급 등 상세 항목은 별도 상세 API 호출 및 데이터 스키마 검증이 필요합니다. 현재 자동 수집기는 병원 기본목록까지 구현되어 있으며, 상세 자원 데이터는 추가 연결 단계입니다.
