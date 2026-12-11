# FaceShield — 이미지 얼굴 자동 모자이크 프로그램

## 1. 프로젝트 개요

FaceShield는 사진 속 사람의 얼굴을 OpenCV로 자동 검출하여 모자이크 또는 블러를 적용하는 Python 프로그램이다. 사진을 공유하기 전에 얼굴 노출을 줄이는 데 도움을 주는 것을 목표로 한다. 별도의 서버나 AI API 없이 로컬 컴퓨터에서 작동한다.

## 2. 주요 기능 및 실행 예시

- 이미지 불러오기 및 얼굴 개수 표시
- 얼굴 영역 자동 검출 및 여유 영역을 포함한 모자이크/가우시안 블러
- 강도 1~100 조절, 원본과 결과의 나란히 보기
- PNG/JPG로 결과 저장(원본 파일 덮어쓰기 방지)
- 얼굴을 찾지 못했을 때 경고 및 저장 제한
- GUI 및 명령줄(CLI) 방식 지원, 한글 파일 경로 지원

### 실제 GUI 실행 화면

![FaceShield GUI 실행 화면](assets/demo.png)

### 필터별 결과

| 원본 | 모자이크 | 블러 |
| --- | --- | --- |
| ![원본](assets/sample.png) | ![모자이크](assets/protected.png) | ![블러](assets/blurred.png) |

위 예시는 포함된 샘플 이미지로 실행하여 생성한 결과이다. GUI 화면은 Linux/Tk 8.6 환경에서 캡처하였다.

## 3. 개발 환경 및 설치

검증 환경: Python 3.13.5, Tk 8.6, OpenCV 4.13.0, NumPy 2.3.5. Python 3.11~3.13 사용을 권장한다. Windows에서는 공식 Python 설치 시 Tcl/Tk 옵션을 포함한다.

| 패키지 | 버전 | 사용 목적 |
| --- | --- | --- |
| opencv-python | 4.13.0.92 | 얼굴 검출 및 영상 처리 |
| numpy | 2.3.5 | 이미지 배열 및 파일 처리 |
| tkinter | 8.6 (검증 환경) | GUI, Python 표준 라이브러리 |

프로젝트 폴더(`main.py`가 있는 폴더)에서 실행한다.

```bash
python -m pip install -r requirements.txt
python main.py
```

Windows에서 `python` 대신 `py` 명령을 사용해도 된다. 별도 모델 다운로드는 필요하지 않다. OpenCV 패키지에 포함된 Haar cascade 모델을 사용한다. Linux에서는 Tkinter가 설치되어 있지 않으면 배포판의 Python/Tk 패키지를 추가 설치한다.

## 4. 실행 방법

### GUI

1. `python main.py`를 실행한다.
2. `Open image`로 사진을 선택하거나 `Try sample`로 예제 사진을 불러온다.
3. `Pixelate` 또는 `Blur`를 선택하고 `Strength`를 조절한다.
4. 검출된 얼굴과 결과 이미지를 확인한다.
5. `Save result`를 눌러 원본과 다른 경로에 저장한다.

### CLI

```bash
python main.py --input assets/sample.png --output protected.png --strength 80 --mode pixelate
python main.py --input assets/sample.png --output protected.jpg --strength 90 --mode blur
```

## 5. 구현 방식

1. 이미지를 읽고 검출 속도를 위해 필요한 경우 축소한다.
2. 회색조 변환과 히스토그램 평활화를 적용한다.
3. Haar cascade 분류기의 `detectMultiScale`로 얼굴 후보의 좌표를 찾고 원래 이미지 좌표로 환산한다.
4. 각 얼굴의 주변 영역을 조금 확장하여 잘라낸다.
5. 모자이크는 얼굴 영역을 축소한 뒤 최근접 보간으로 확대하고, 블러는 가우시안 필터를 적용한다.
6. 원본 복사본에 처리 결과를 합성하여 출력한다.

## 6. 파일 구성

```text
JangSuHyeok/
├── main.py              # 실행 진입점 / CLI
├── gui.py               # Tkinter 화면 (Custom 모듈)
├── privacy.py           # 얼굴 검출, 필터, 이미지 I/O (Custom 모듈)
├── requirements.txt     # 의존 패키지 버전
├── README.md
├── LICENSE
├── .gitignore
├── assets/
│   ├── sample.png       # 예제 원본
│   ├── protected.png    # 모자이크 결과
│   ├── blurred.png      # 블러 결과
│   └── demo.png         # 실제 GUI 실행 화면
└── tests/
    └── test_privacy.py  # 자동 테스트
```

## 7. 테스트 및 한계

Windows Git Bash에서 경로 문제가 발생할 경우:

```bash
python -m unittest discover -s "$(cygpath -w "$PWD/tests")" -p "test_privacy.py" -v
```

Python 3.13.5/Linux 환경에서 자동 테스트 6개(샘플 얼굴 검출, 얼굴 없는 이미지, 원본 보존과 두 필터 적용, 한글 경로 읽기/쓰기, 경계 영역, 잘못된 강도 입력)를 통과했다. GUI 샘플 불러오기, 미리 보기, 필터 및 강도 변경도 확인했다. Windows 11 및 Python 3.14.5 환경에서도 얼굴 자동 검출, 모자이크 및 블러 처리, 강도 조절, 결과 이미지 저장 기능의 정상 작동을 확인하였다. 또한 자동 테스트 6개를 모두 통과하였다.

Haar cascade는 측면 얼굴, 작거나 가려진 얼굴 등을 놓칠 수 있으며 얼굴이 아닌 곳을 잘못 검출할 수도 있다. 모자이크와 블러만으로 완전한 익명성이 보장되지 않으므로 실제 사진을 공유하기 전에 모든 얼굴 및 식별 정보가 가려졌는지 직접 확인해야 한다.

## 8. 참고 자료 및 라이선스

- [OpenCV Cascade Classifier 공식 문서](https://docs.opencv.org/4.5.3/db/d28/tutorial_cascade_classifier.html)
- [OpenCV Haar Cascade 얼굴 검출 공식 문서](https://docs.opencv.org/3.4.1/d7/d8b/tutorial_py_face_detection.html) (일반적인 얼굴 검출 방식 참고)
- [Python Tkinter 문서](https://docs.python.org/3/library/tkinter.html)
- [scikit-image 데이터 설명](https://scikit-image.org/docs/0.21.x/api/skimage.data.html): NASA의 Eileen Collins 사진(`astronaut`), 공개 도메인. 예제 및 처리 결과에 사용. scikit-image는 프로젝트 실행에 필요하지 않다.
- OpenAI ChatGPT: 주제 설계, 코드 및 문서 초안 생성, 테스트 작성 지원에 활용.

프로젝트 소스 코드는 MIT License로 공개한다. 외부 라이브러리와 예제 사진은 각자의 라이선스/이용 조건을 따른다.
