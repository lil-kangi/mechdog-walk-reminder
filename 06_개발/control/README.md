# control: 조르기 동작

| 파일 | 내용 |
| --- | --- |
| `nag_timer.py` | 앉은 시간에 따라 조르기 3단계 동작 (카메라 없이 시간만으로 동작하는 뼈대) |

## 실행 방법

1. Hiwonder Python Editor V1.0.8에서 MechDog을 USB로 연결하고 COM 포트를 연결한다.
2. Device의 `main.py`를 열고 내용을 `nag_timer.py`로 바꾼다.
3. MechDog을 바닥에 두고 Download and Run(여섯 번째 아이콘)을 누른다.
4. 테스트는 `UNIT = 1`(초 단위), 시연은 `UNIT = 60`(분 단위)으로 바꾼다.

## 단계

| 단계 | 시간 (UNIT 배수) | 동작 |
| --- | --- | --- |
| 1단계: 빤히 보기 | 25 | `nodding_motion` |
| 2단계: 놀자 조르기 | 30 | `stretch_oneself` |
| 3단계: 다가와 앞발 들기 | 32 | 앞으로 2초 걷기 → `handshake` |
| 계속 무시 | 45 | `go_prone` |

## 주의

- 코드에 한글을 쓰지 않는다 (주석, `print` 포함). 한글이 있으면 MechDog에 올릴 때 글자가 깨져서 `SyntaxError`가 난다.
- `main.py`는 전원을 켤 때마다 자동 실행된다. 앱으로만 조종하려면 `main.py`를 `pass` 한 줄로 바꿔 올린다.
- Device의 `boot.py`는 앱(Wonderbot) 블루투스 조종용 공장 프로그램이므로 수정·삭제하지 않는다.
- 편집기에서 PC에 저장할 때는 영어 경로(예: `C:\Hiwonder\code`)를 쓴다. 한글 경로에서는 편집기가 강제 종료된다.

## 다음 할 일

- 얼굴 인식 연결: 전원을 켠 시점이 아니라 얼굴이 보이기 시작한 시점부터 시간을 잰다.
- 소리 추가: MP3 모듈로 2단계에 낑낑 소리, 3단계에 짖는 소리를 넣는다.
