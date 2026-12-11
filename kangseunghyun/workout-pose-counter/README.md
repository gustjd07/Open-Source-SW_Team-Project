# Workout-Pose-Counter

OpenCV와 MediaPipe Pose를 활용하여 실시간 웹캠 또는 운동 영상에서 관절 각도를 분석하고, 푸시업(Push-up) 및 스쿼트(Squat) 횟수 카운팅과 자세 피드백을 제공하는 오픈소스 프로그램입니다.

## 1. 프로젝트 개요
- 실시간 인체 관절(Landmark) 추출 및 사잇각 연산 (pose_core.angle_utils)
- 가동 범위(ROM) 임계값 기반 자동 횟수 카운팅 및 진행률 게이지 시각화 (pose_core.exercise_counter)
- 푸시업 동작 시 몸통 일직선 정렬(어깨-엉덩이-발목) 이탈 감지 및 경고 알림

## 2. 데모 예시
![Demo Preview](assets/demo_preview.png)

## 3. 사용한 패키지 및 버전
- opencv-contrib-python >= 4.10
- mediapipe == 1.3.0
- numpy >= 1.26
- 설치 명령어: pip install -r requirements.txt

## 4. 실행 방법
- 푸시업 모드: python main.py --source 0 --exercise pushup
- 스쿼트 모드: python main.py --source 0 --exercise squat
- 단축키: r (카운트 초기화), q (종료)

## 5. 디렉토리 구조
- pose_core/angle_utils.py: 관절 좌표 기반 사잇각 계산 Custom 모듈
- pose_core/exercise_counter.py: 운동 상태 머신 및 자세 판별 Custom 모듈
- pose_core/visualizer.py: 상태 패널 및 진행률 게이지 렌더링 Custom 모듈
- main.py: 웹캠 및 동영상 분석 실행 스크립트

## 6. 참고 자료 (References)
- MediaPipe Pose Landmarker Official Documentation ([https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker))
- OpenCV-Python Tutorials ([https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html))
- Practical-CV/Measuring-Size-of-Objects-with-OpenCV ([https://github.com/Practical-CV/Measuring-Size-of-Objects-with-OpenCV](https://github.com/Practical-CV/Measuring-Size-of-Objects-with-OpenCV))
