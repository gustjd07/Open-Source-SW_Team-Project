# Smart Traffic Flow Analyzer

**스마트시티 도시 교통량·도로 혼잡도 분석 대시보드**

## 1. 프로젝트 개요

Smart Traffic Flow Analyzer는 시간대별 도로 교통량과 평균 주행속도 데이터를 분석해 도로 구간별 교통 흐름을 확인하는 Python 기반 오픈소스 소프트웨어입니다. 사용자는 CSV 데이터를 불러와 총 교통량, 평균 주행속도, 도로 용량 대비 교통량(V/C 비율), 혼잡도 분포를 확인할 수 있습니다.

이 프로젝트는 스마트시티에서 교통 데이터를 활용해 혼잡 시간대와 혼잡 구간을 파악하는 기본적인 분석 과정을 보여주는 것을 목적으로 합니다.

## 2. 주요 기능

- CSV 교통 데이터 업로드 및 기본 예시 데이터 제공
- 잘못된 날짜·숫자·용량 데이터 검증 및 정리
- 도로별 V/C 비율 계산
- V/C 비율에 따른 혼잡도 분류: 원활 / 보통 / 혼잡 / 매우 혼잡
- 총 교통량, 평균 주행속도, 평균 V/C 비율 등 핵심 지표 표시
- 시간대별 평균 교통량 선 그래프
- 도로별 평균 주행속도 막대그래프
- 혼잡도별 관측 건수 도넛 그래프
- 분석 결과 CSV 다운로드

## 3. 실행 화면 예시

아래 이미지는 프로그램에 포함된 가상 예시 데이터를 바탕으로 만든 결과 미리보기입니다.

![Dashboard preview](assets/demo_preview.png)

## 4. 사용 기술 및 패키지

| 패키지 | 버전 | 사용 목적 |
|---|---:|---|
| Python | 3.11 이상 권장 | 프로그램 실행 |
| Streamlit | 1.68.0 | 대시보드 웹 UI |
| Pandas | 3.1.2 | CSV 데이터 처리 및 분석 |
| Plotly | 7.2.0 | 인터랙티브 그래프 |

## 5. 설치 방법

프로젝트 폴더에서 아래 명령어를 실행합니다.

```bash
python -m venv .venv
```

Windows:

```bash
.venv\\Scripts\\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

필요한 패키지를 설치합니다.

```bash
pip install -r requirements.txt
```

## 6. 실행 방법

프로젝트 폴더에서 아래 명령어를 실행합니다.

```bash
streamlit run app.py
```

브라우저가 열리면 대시보드가 표시됩니다. CSV 파일을 업로드하지 않으면 `data/sample_traffic.csv`의 예시 데이터로 실행됩니다.

## 7. CSV 파일 형식

업로드 파일은 다음 열을 포함해야 합니다.

| 열 이름 | 설명 | 예시 |
|---|---|---|
| `timestamp` | 관측 일시 | `2026-12-01 08:00:00` |
| `road_name` | 도로 구간 이름 | `중앙대로` |
| `vehicle_count` | 해당 시간의 차량 수(대) | `820` |
| `avg_speed_kmh` | 평균 주행속도(km/h) | `32.5` |
| `capacity_per_hour` | 해당 도로의 시간당 처리 용량(대) | `1000` |

## 8. 분석 기준 및 주의사항

V/C 비율은 `vehicle_count / capacity_per_hour`로 계산합니다. 프로그램의 시연용 혼잡도 분류 기준은 다음과 같습니다.

- 원활: V/C < 0.60
- 보통: 0.60 ≤ V/C < 0.80
- 혼잡: 0.80 ≤ V/C < 1.00
- 매우 혼잡: V/C ≥ 1.00

위 경계값은 이 프로젝트에서 결과를 쉽게 해석하기 위해 정한 **예시 기준**이며, 정부·지자체의 공식 교통 등급이나 실제 교통 통제 기준이 아닙니다. 실제 도시 분석에 적용할 때는 도로 유형, 차로 수, 신호 운영, 지역별 교통 특성에 맞춰 용량과 기준을 검증해야 합니다.

`data/sample_traffic.csv`는 소프트웨어 시연을 위해 생성한 **가상 데이터**입니다. 실제 도로에서 측정한 교통량이 아닙니다.

## 9. 테스트

프로젝트 폴더에서 아래 명령어를 실행합니다.

```bash
python -m unittest discover -s tests -v
```

## 10. 프로젝트 구조

```text
smart-traffic-flow-analyzer/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── sample_traffic.csv
├── src/
│   ├── __init__.py
│   └── traffic_analyzer.py
├── tests/
│   └── test_traffic_analyzer.py
└── assets/
    └── demo_preview.png
```

## 11. 참고 자료

- Streamlit documentation: https://docs.streamlit.io/
- Pandas documentation: https://pandas.pydata.org/docs/
- Plotly Python documentation: https://plotly.com/python/
- Python documentation: https://docs.python.org/3/

## 12. 라이선스

MIT License. 수업 프로젝트의 학습 및 개선을 위해 자유롭게 수정·배포할 수 있습니다.

## Windows troubleshooting

- This project requires Python 3.11 or newer.
- If `run_windows.bat` cannot locate Python, install Python 3.11+ and enable the installer option to add Python to PATH.
- If the batch file still fails, open Command Prompt in this folder and run:

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

## 13. '스마트시티 도시 교통량·도로 혼잡도 분석' Online App

[Open Smart Traffic Flow Analyzer](https://ggjla82dsilgrmvrasaetz.streamlit.app/)
