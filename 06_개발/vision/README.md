# vision: 얼굴 인식

| 파일 | 내용 |
| --- | --- |
| `face_test.py` | 카메라 앞에 얼굴이 있는지 없는지 출력 창에 찍는 테스트 |
| `accuracy_test.py` | 앉기·비키기를 반복하며 얼굴 판정 정확도를 자동으로 세는 측정 코드 |

- 2026-11-16 조아람 MechDog에서 얼굴 있음/없음이 찍히는 것을 확인했다.

&nbsp;

## 실행 방법

1. 카메라(머리 위 검은 상자)를 4핀 케이블로 MechDog 몸통 **1번 칸**에 꽂는다.
   - 몸통 칸 번호와 코드의 통로 번호가 엇갈려 있다 → 아래 "몸통 칸과 코드 번호" 참고.
2. Hiwonder Python Editor에서 MechDog을 연결(네 번째 아이콘)하고 `face_test.py`를 연다.
3. Download and Run(여섯 번째 아이콘)을 누르고 카메라 앞에 얼굴을 보였다 치웠다 한다.
4. 출력 창에 `FACE x,y,w,h = ...`와 `no face`가 번갈아 나오면 성공이다.

&nbsp;

## 결과가 이상할 때

| 출력 | 원인과 할 일 |
| --- | --- |
| `read error: [Errno 19] ENODEV` | MechDog이 카메라(`0x52`)를 못 찾음<br>① 꽂은 칸과 코드의 `CAM_SLOT`이 같은지 확인<br>② 카메라에 얼굴 인식 프로그램이 없다 → 아래 "카메라 프로그램" |
| 얼굴을 보여도 `no face`만 나옴 | 조명, 거리 확인 (정면 30~50cm에서 잘 잡힘) |
| 실행했는데 다른 파일 내용이 돌아감 | 편집기가 파일을 잘못 올린 것 → 편집기를 껐다 켜고 다시 올린다 |

&nbsp;

## 카메라와 주고받는 값

| 항목 | 값 |
| --- | --- |
| 카메라 주소 | `0x52` |
| 카메라 칸 | 몸통 1번 칸 (`CAM_SLOT = 1`) → 코드 안에서 `IIC(2)`로 바뀜 |
| 얼굴 데이터 위치 | `0x01` |
| 받는 값 | 4바이트: x, y, w(너비), h(높이) |
| 얼굴 있음 | w가 0보다 크면 |

- 정면 30~50cm에서 w는 약 85 ~ 170이 나왔다.
- h는 255를 넘으면 0부터 다시 센다 (1바이트라서). 판단에는 w만 쓴다.
- 실행 직후 첫 값이 `165, 165, 165, 165`처럼 이상하게 나올 수 있다.

&nbsp;

## 몸통 칸과 코드 번호

2026-11-16 조아람 MechDog에서 칸마다 꽂아 보고 확인했다.

| 몸통 칸 | 코드 | 이미 연결된 장치 |
| --- | --- | --- |
| 1번 칸 | `IIC(2)` | 없음 → **카메라** |
| 2번 칸 | `IIC(1)` | 초음파 센서(`0x77`), 기울기 센서(`0x6a`)와 같은 통로 |
| 3번 칸 | I2C 아님 (IO32, IO33) | 도트 화면 예정 |

- 코드에서 쓸 수 있는 통로는 `IIC(1)`, `IIC(2)` 두 개뿐이다.
- 3번 칸은 I2C가 아니다 (IO32, IO33 → 도트 화면). 문유나 포트 정리와 같음.
- 칸과 번호의 짝은 Hiwonder 라이브러리가 정한 것이라 바꿀 수 없다. 대신 코드에서는 칸 번호만 쓴다.

```python
SLOT_TO_IIC = {1: 2, 2: 1}   # body slot -> Hiwonder_IIC.IIC() number
CAM_SLOT = 1                 # camera is in body slot 1
cam_iic = Hiwonder_IIC.IIC(SLOT_TO_IIC[CAM_SLOT])
```
- 얼굴이 계속 있어도 가끔 한 번씩 `no face`가 낀다 → 판단 로직에서 30초 규칙으로 거른다.

&nbsp;

## 카메라 프로그램

키트의 카메라에는 처음에 다른 프로그램(와이파이 영상 전송 데모)이 들어 있어서 MechDog에 대답하지 않았다. 아래 순서로 얼굴 인식 프로그램을 넣었다.

| 항목 | 값 |
| --- | --- |
| 원본 코드 | [FaceDetection.zip](https://wiki.hiwonder.com/projects/ESP32-S3/en/latest/_static/source_code/FaceDetection.zip) (Hiwonder 위키) |
| Arduino 보드 패키지 | esp32 by Espressif **2.0.11** (3.x에서는 안 됨) |
| 보드 | ESP32S3 Dev Module |
| PSRAM | **OPI PSRAM** (위키 그림은 Disabled지만, 그러면 `frame buffer malloc failed`로 카메라가 안 켜짐) |
| Upload Speed | 230400 (921600은 데이터가 깨짐) |
| 나머지 | 기본값 |

1. MechDog 전원을 끄고 카메라 상자에서 4핀 케이블을 뺀다.
2. USB 케이블을 카메라 상자의 C타입 포트에 꽂고 PC에 연결한다.
3. Arduino IDE에서 위 설정으로 `FaceDetection.ino`를 업로드한다.
4. USB를 빼고 4핀 케이블을 다시 꽂는다.

- 원래 카메라 프로그램은 조아람 PC `C:\Hiwonder\backup\`에 백업해 두었다 (되돌릴 때 사용).

&nbsp;

## 다른 MechDog 카메라에 넣기 (집에서, 크롬만으로)

Arduino IDE 없이 웹 도구로 넣는 방법. 한 대에 5분 정도.

| 준비물 | 내용 |
| --- | --- |
| 파일 | `mechdog_camera_face_0x0.bin` (약 1MB, 조아람이 카톡·구글 드라이브로 전달) |
| 브라우저 | 크롬 또는 엣지 (다른 브라우저는 안 됨) |
| 케이블 | C타입 USB 케이블 (MechDog에 쓰던 것) |

1. MechDog 전원을 끄고, 머리 위 카메라 상자에서 **4핀 케이블을 뺀다**.
2. USB 케이블을 **카메라 상자의 C타입 포트**에 꽂고 PC에 연결한다 (MechDog 몸통 아님).
3. 크롬에서 <https://espressif.github.io/esptool-js/> 를 연다.
4. **Baudrate**를 `115200`으로 바꾼다 (빠른 속도는 데이터가 깨질 수 있음).
5. **Connect**를 누르고 목록에서 `USB-SERIAL CH340 (COM숫자)`를 골라 연결한다.
   - 아래 글자 창에 `ESP32-S3`가 보이면 맞게 연결된 것
   - `ESP32`만 보이면 MechDog 몸통에 꽂은 것 → 2번으로 돌아가기
6. **Flash Address**가 `0x0`인지 확인하고, 파일 선택에서 `mechdog_camera_face_0x0.bin`을 고른다.
7. **Program**을 누르고 끝날 때까지 기다린다 (1~2분). **Erase Flash는 누르지 않는다.**
8. 끝나면 **Disconnect**를 누르고 USB를 뺀다.
9. 4핀 케이블을 카메라 상자와 몸통 **1번 칸**에 다시 꽂는다.
10. `face_test.py`를 실행해서 `FACE`, `no face`가 나오면 성공.

- 화면이 설명과 다르거나 에러가 나면 화면을 캡처해서 조아람에게 보낸다.
- 파일 내용: `FaceDetection.ino`를 위 설정(2.0.11, OPI PSRAM)으로 컴파일하고 bootloader·partitions·app을 하나로 합친 것 (주소 0x0부터).

&nbsp;

## 정확도 측정 (accuracy_test.py)

정확도 시험 UT-01([테스트 계획서](../../07_테스트/테스트계획서.md))에 쓰는 코드. 1회 = 앉기 30초 + 비키기 30초, 조건 4개 × 5회 = 20회 (11/23 바꿈).

1. 카메라는 몸통 1번 칸, MechDog를 평소 쓰는 자리에 둔다 (얼굴보다 조금 낮게, 정면 40~50cm, 렌즈가 얼굴 쪽).
2. 맨 위 `CONDITION`에 조건을 적는다: `normal`(평소 작업) / `head_turned`(고개 옆으로) / `head_down`(책 보며 숙임) / `dark`(스탠드만)
3. 실행하면 엎드린 뒤 소리로 안내한다.
   - 삐 1번 → 5초 안에 앉아서 조건대로 (30초)
   - 삐삐 2번 → 5초 안에 카메라 앞에서 비키기 (30초)
   - 삐삐삐 3번 → 끝. 5회면 약 6분
4. 회차마다 O/X가 출력되고 MechDog 안 `acc_result.txt`에 바로 저장된다 (중간에 끊겨도 남음).

| 판정 | O 기준 | X면 |
| --- | --- | --- |
| 앉기 | 10초 안에 얼굴을 잡고(`FIRST_S`), 15초 넘게 놓치지 않음(`MISS_S`, 시연 모드 이석 판단과 같음) | 놓친 경우 (있는데 없음) |
| 비키기 | 얼굴을 한 번도 안 잡음 | 잘못 잡은 경우 (없는데 있음) |

- 조건별 결과: 앉기 O 수, 비키기 O 수, 전체 정확도(10판정 중 O). 20회 전체 = 40판정, 목표 95%
- `POSE = "down"`: 시간 셀 때처럼 엎드려서 잰다 (문유나 `motion.py` 필요, 없으면 내장 `go_prone`)
- 11/18 방식(라운드, 몸 들기, 프레임별 정확도)은 git 기록에 남아 있음

### 11/18 측정 결과 (조아람, 좌식 책상)

조건: 거리 50cm, 눈높이 − 카메라 약 30cm, 앉아서 평소처럼 컴퓨터 작업

| 조건 | 얼굴 판정 | 정확도 | 재현율 |
| --- | --- | --- | --- |
| 기본 자세 | 앉아 있어도 한 번도 못 찾음 | 50% | 0% |
| 몸 들기 12~13단계 (약 11도) | 한자리에 계속 앉아 있으면 잡히지만, 앉기·비키기를 반복하면 거의 못 찾음 | 51% | 2% |
| 화면 바로 옆 + 책 받침대(약 10cm) + 17단계 | 처음 15초 정도만 잡힘 | 55~59% | 10~21% |

- 카메라 자체는 정상: 렌즈 정면 30cm에서는 50/50.
- 없는데 있다고 하는 실수(오탐)는 거의 없음.
- 결론: 좌식 환경에서는 앉아서 일하는 얼굴을 안정적으로 못 잡음 → 책상 환경에서도 측정해 비교 필요. 강아지 자리(높이, 화면과의 거리)에 크게 좌우됨.
- 같은 날 초음파 시험: 화면 옆·책 위에서는 사람(앉음 중간값 81cm)과 주변 물건(비움 중간값 53cm)이 구분되지 않음.

&nbsp;

## 참고 자료

- [MechDog 위키 9.4 Face Detection](https://wiki.hiwonder.com/projects/MechDog/en/latest/docs/9.IOT_Expanded_Lesson.html)
- [ESP32-S3 모듈: 다른 컨트롤러와 통신](https://docs.hiwonder.com/projects/ESP32-S3/en/latest/docs/4.Communicate_with_Other_Controllers.html)
- [ESP32-S3 모듈: 개발 환경 설정](https://wiki.hiwonder.com/projects/ESP32-S3/en/latest/docs/2.set_up_development_environment.html)
