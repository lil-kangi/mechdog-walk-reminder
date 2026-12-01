# sound: 소리 파일, 도트 화면 표정

- MP3 모듈에 넣는 소리 파일 (`0001.mp3` 형식)
- 도트 화면 표정 코드
- 어떤 상황에 어떤 소리·표정인지 → [소리·표정 목록](../../05_설계/소리표정목록.md)

| 파일 | 내용 |
| --- | --- |
| `mp3/0001.mp3` ~ `0007.mp3`, `0025.mp3` | 강아지 소리 8개 (TF 카드에 그대로 복사, 출처·라이선스는 소리·표정 목록 2장) |
| `mp3/0008.mp3` ~ `0015.mp3` | 말소리 8개, 강아지 소리 1초 뒤에 나옴 (Fish Audio AI 음성, 12/1, 문장·출처는 소리·표정 목록 2장)<br>**개인·프로젝트 용도로만, 유튜브 등 외부에 영상 올리기 금지** |
| `sound_face.py` | 소리 재생, 표정 띄우기, 장면별 소리+표정을 한 줄로 부르기 |
| `dog_faces.py` | 표정 그림 9개 (`sound_face.py`가 불러 씀) |
| `check_files.py` | Download한 소리·표정·동작·시연 파일 5개가 MechDog 안에서 깨지지 않았는지 확인 |

- 한 파일로 만들었더니 (약 4.3KB) Download 중에 글자 300자가 빠져서 `SyntaxError` → 두 파일로 나눔 (각 1.7KB 정도)
- 1.7KB에서도 가끔 빠짐 → 이상한 `SyntaxError`가 나면 한 번 더 Download, `check_files.py`로 모두 `OK`인지 확인
  - `check_files.py`의 숫자는 줄바꿈을 뺀 글자 수 (11/19 고침: 처음엔 줄바꿈을 1글자로 잘못 세서 실제로는 멀쩡한데 BROKEN이 나왔음). 파일을 고치면 숫자도 같이 고쳐야 함

&nbsp;

## 준비

- MP3 모듈: 몸통 2번 포트, TF 카드 `MP3` 폴더에 `0001.mp3` ~ `0015.mp3`, `0025.mp3`
- 도트 화면: 몸통 3번 포트

**TF 카드에 소리 넣기**

1. MP3 모듈에서 TF 카드를 빼서 카드 리더기로 PC에 꽂는다.
2. 카드 안 `MP3` 폴더에 `mp3/0001.mp3` ~ `0015.mp3`, `0025.mp3`를 그대로 복사한다.
   - 원래 들어 있던 음악 파일(`0016` ~ `0024`)은 지우지 않는다 (빌린 키트). 반납 전에 `0001` ~ `0015`, `0025`만 지운다.
   - 번호 순서대로 한 번에 복사한다 (순서가 섞이면 번호와 다른 소리가 나올 수 있음).
   - 이미 0001 ~ 0007이 있으면 `0008` ~ `0015`만 더 넣으면 된다.
3. 카드를 MP3 모듈에 다시 꽂는다. `say(1)` ~ `say(15)`로 소리 확인 (배터리 전원을 켜야 소리가 남)

&nbsp;

## 실행 방법 (혼자 테스트)

1. `sound_face.py`, `dog_faces.py`를 `C:\Hiwonder\code`에 복사한다. (한글 경로에서는 편집기가 꺼짐)
2. Python Editor에서 `dog_faces.py`를 열고 Download (MechDog에 저장만)
3. `sound_face.py`를 열고 Download and Run → 장면 9개가 5초씩 소리+표정으로 나온다.

&nbsp;

## 다른 코드에서 쓰기

1. `dog_faces.py`, `sound_face.py` 두 파일을 MechDog에 한 번 Download 해 둔다.
2. 코드 위쪽에 `from sound_face import react, say, face`
3. 필요한 곳에 한 줄씩 넣는다.

```python
react("look")     # 25min: sniff sound + stare face
say(2)            # sound only (0002 bark)
face("smile")     # face only
```

| 장면 이름 | 상황 | 소리 | 표정 이름 |
| --- | --- | --- | --- |
| `wait` | 대기 (앉은 시간 세는 중) | 없음 | `basic` 기본 |
| `look` | 25분째 | 0007 칭얼거림 | `stare` 빤히 |
| `play_pose` | 30분째 | 0001 신나게 짖음 | `pitiful` 애처로움 |
| `come_and_paw` | 32분째 | 0002 왕왕왕 – 왕왕 | `bark` 짖음 |
| `sulk` | 계속 무시 | 0004 서운한 낑 | `sad` 시무룩 |
| `hand` | 손 대기 → 기다려 | 0006 짧은 헥헥 | `closed` 감은 눈 |
| `stretch` | 일어남 → 기지개 | 0005 하품 | `squeeze` 질끈 감은 눈 |
| `welcome` | 돌아와 앉음 | 0003 신나게 짖음 | `smile` 웃는 눈 |
| `battery` | 배터리 부족 | 0025 끙 | `tired` 지친 눈 (X_X) |

- `look`, `play_pose`, `come_and_paw`, `sulk`는 control 코드의 단계 이름과 같게 맞춤
- 소리는 동작이 시작할 때 같이 부르면 됨

&nbsp;

## 주의

- `mp3.play()`만 보내면 소리가 안 나고 `volume()`을 같이 보내야 남 → `say()` 안에 넣어 둠
- 볼륨: 강아지 소리 8개 모두 90 (`VOLUME_BY_SOUND`), 장면별 크기 차이는 파일에 담음, 말소리 0008 ~ 0015도 90 (`VOLUME`, 12/1)
- 도트 밝기 1 (4는 너무 눈부심), 빨간색만 나옴
- 표정을 고치려면 `dog_faces.py`의 그림(`#`, `.`)만 바꾸면 됨
- 파일이 크면 Download 중에 글자가 빠질 수 있음 → 이상한 `SyntaxError`가 나면 파일 크기부터 의심
