# Thumbnail Analyzer (썸네일 이미지 분석기)

## 1. 프로젝트 개요 및 제작 동기

예전부터 유튜브에 직접 영상을 편집하여 업로드한 경험이 있다. 썸네일을 제작할 때는 이미지의 밝기나 색상 등을 주로 눈으로 판단했는데, 오픈소스 SW 수업에서 배운 OpenCV를 활용하면 이러한 특징을 수치로 확인할 수 있겠다고 생각했다. 이를 바탕으로 썸네일 이미지를 분석하고 결과를 저장할 수 있는 프로그램을 기획하였다.

## 2. 주요 기능

| 기능 | 설명 |
| --- | --- |
| 이미지 크기 및 비율 | 이미지의 가로·세로 크기와 화면 비율을 표시한다. |
| 밝기 | 흑백 이미지의 평균 밝기를 0~100으로 환산한다. |
| 대비 | 흑백 이미지의 밝기 표준편차를 0~100으로 환산한다. |
| 채도 | HSV 색 공간의 채도 평균을 0~100으로 환산한다. |
| 선명도 | Laplacian 필터 결과의 분산으로 측정한다. |
| 대표 색상 | K-means를 이용하여 주요 색상 최대 5개와 점유율을 추출한다. |
| 결과 저장 | 분석 결과를 PNG 이미지 또는 JSON 파일로 저장한다. |

대표 색상 점유율은 표본을 이용한 근삿값이며, 선명도는 상대적인 지표이다. 클릭률을 예측하는 프로그램은 아니다.

## 3. 실행 예시

유튜브 썸네일 캡처 이미지를 분석 예시로 사용하였다.

### 분석에 사용한 이미지

![썸네일 예시](examples/sample.jpg)

### 실제 분석 결과

![분석 결과](examples/demo_report.png)

원본 분석 데이터는 `examples/demo_metrics.json`에서 확인할 수 있다.

## 4. 사용 환경 및 라이브러리

아래 버전은 분석 코드와 테스트를 실행한 개발 환경 기준이다.

- Python 3.13.5
- OpenCV (opencv-python) 4.13.0.92
- NumPy 2.3.5
- Tkinter (Python 표준 라이브러리, GUI 구현)

## 5. 설치 및 실행 방법

프로젝트 폴더에서 명령 프롬프트(CMD)를 열고 다음 명령을 입력한다.

```bash
python -m pip install -r requirements.txt
python main.py
```

프로그램 창에서 이미지 선택 버튼을 눌러 사진을 불러온다. 분석 결과는 결과 PNG 저장 또는 데이터 JSON 저장 버튼으로 저장할 수 있다.

명령행으로 분석하려면 다음과 같이 실행한다.

```bash
python main.py examples/sample.jpg --output report.png --json metrics.json
```

기능 테스트:

```bash
python -m unittest discover -s tests -v
```

단색 이미지, 대표 색상 추출, 흐림에 따른 선명도 변화, 한글 파일 경로 및 결과 이미지 생성 테스트를 통과했다. 실제 제출 환경에서 GUI 실행 및 저장 기능은 추가 확인이 필요하다.

## 6. 파일 구성

```text
thumbnail_analyzer/
├── main.py                # 프로그램 실행 및 GUI
├── analyzer.py            # 이미지 분석 기능
├── requirements.txt       # 패키지 버전
├── README.md              # 프로젝트 설명
├── LICENSE                # 소스 코드 라이선스
├── examples/
│   ├── sample.jpg          # 유튜브 썸네일 캡처
│   ├── demo_report.png     # 실제 분석 결과
│   └── demo_metrics.json   # 분석 수치
└── tests/
    └── test_analyzer.py   # 기능 테스트
```

## 7. 참고 자료 및 AI 활용

- OpenCV 공식 문서: https://docs.opencv.org/4.x/
- NumPy 공식 문서: https://numpy.org/doc/
- Tkinter 공식 문서: https://docs.python.org/3/library/tkinter.html
- 코드 초안, README 작성 및 테스트 구성에 ChatGPT를 활용하였다.

## 8. 라이선스

소스 코드는 MIT 라이선스를 따른다. 외부 라이브러리와 예시 썸네일 이미지의 권리는 각각 별도로 적용되며, 예시 이미지에는 소스 코드의 MIT 라이선스를 적용하지 않는다.
