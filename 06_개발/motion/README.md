# motion: 동작 파일

| 파일 | 내용 |
| --- | --- |
| `dog_down.rob` | 서기 → 엎드림 (대기, 기다려, 배터리 부족에 사용) |
| `dog_playbow.rob` | 서기 → 놀자 자세 (앞은 낮게, 엉덩이는 높게) |
| `dog_stomp.rob` | 놀자 자세에서 앞발 번갈아 들기 (발 구르기) |
| `dog_welcome.rob` | 서기 → 엉덩이 좌우로 3번 흔들기 → 엎드림 (반기기) |
| `dog_moves.py` | 위 동작들의 숫자 (`.rob` 값 그대로) |
| `motion.py` | `play("이름")`으로 동작 재생 (`dog_moves.py`를 불러 씀) |
| `autostart_on.py` | 전원만 켜면 `sit_dog.py`가 시작되게 함 (원래 `main.py`는 `main_backup.py`로 백업) |
| `autostart_off.py` | 원래 `main.py`로 되돌림 (앱 조종이 다시 됨) |
| `demo_scenes.py` | 대비용 시연: 카메라 없이 장면 1~6을 순서대로 (동작+소리+표정), `USE_HAND = True`면 초음파에 손 댈 때마다 다음 장면 |
| `motion_repeat.py` | 동작 안정성 시험: 동작 하나를 10번 반복하며 기울기 확인 (`MOTION`만 바꿔서 실행) |
| `sonar_test.py` | 초음파 시험: 시연처럼 앉아서 단계마다 거리 값 읽기 |
| `동작시험표.md` | 동작 단계별 시험 결과 (WBS 4.1.3): 장면 시험 5회, 동작 안정성 10번, 엎드렸을 때 손 인식 |
| `무대세팅.md` | 시연 무대 배치 (노트북, MechDog 자리, 촬영 카메라, 스피커 끄기)와 사진 (`images/`) |

&nbsp;

## 실행 방법

**`.rob` 파일 보기·고치기 (MechDog V1.3)**

1. MechDog V1.3 프로그램을 켜고 COM 포트를 연결한다. (Python Editor가 켜져 있으면 끄고 연결)
2. Open action file로 `.rob` 파일을 불러온다.
3. 재생(▶)을 누르면 연결된 MechDog이 순서대로 움직인다.

**코드로 동작 부르기 (Python Editor)**

1. `dog_moves.py`, `motion.py`를 `C:\Hiwonder\code`에 복사한다. (한글 경로에서는 편집기가 꺼짐)
2. `dog_moves.py`를 열고 Download (MechDog에 저장), 그다음 `motion.py`를 Download and Run
3. 놀자 자세 → 발 구르기 2번 → 반기기 → 엎드림 → 서기 순서로 움직인다.

```python
from motion import play, setup

setup(mechdog)      # main code already has a MechDog object -> share it
play("stand")       # 25min: stand still and look
play("playbow")     # 30min: play pose
play("stomp", 2)    # 30min: stomp twice (after playbow)
play("paw_a")       # 32min: one front paw up
play("paw_a")       # 32min: same paw again
play("welcome")     # user came back: wiggle hips -> lie down
play("down")        # wait / battery low: lie down
```

- 기울기 센서: `angles()` (좌우·앞뒤 기울기), `wait_steady()` (흔들림 멈출 때까지), `play_safe(이름, 18)` (18도 넘으면 발 내림). `Hiwonder_IIC.MPU().read_angle()` 사용
- 놀자+발 구르기 뒤에는 `play("stand")`로 다시 서야 카메라가 얼굴을 봄 (11/20 시연 모드에서 확인)
- 서보 값을 `mechdog.set_servo(번호, 값, 시간)`으로 보냄 (11/19 실물 확인, PC 프로그램 필요 없음)
- 동작을 고치려면 `dog_moves.py` 숫자만 바꾸면 됨. `.rob`도 같은 숫자로 맞춰 둔다
- Download 후 이상한 에러가 나면 한 번 더 Download → [check_files.py](../sound/check_files.py)로 확인

&nbsp;

## 장면별 동작 (11/19)

| 장면 | 동작 | 만든 것 |
| --- | --- | --- |
| 대기, 기다려 | `play("down")` 엎드림 | 직접 |
| 25분째 | `play("stand")` 움직이지 않고 서서 바라보기 | 직접 |
| 30분째 | `play("playbow")` + `play("stomp", 2)` | 직접 |
| 32분째 | 0.5초 걷기 (약 10cm) → 흔들림 멈추면 → `play_safe("paw_a", 18)` → 같은 발 한 번 더 (앞발 한쪽 2번) → 똑바로 서기 | 직접 (내장 handshake 값을 따라 함) |
| 일어남 | 내장 `stretch_oneself` (기지개) | 내장 |
| 돌아와 앉음 | `play("welcome")` 엉덩이 흔들기 → 엎드림 | 직접 |
| 배터리 부족 | `play("down")` 지쳐서 엎드림 | 직접 |

- 32분째 바뀐 것: 걷기 1초 → 0.5초 (책상에서 떨어지지 않게, 11/20 팀 결정), 앞발 뒤 똑바로 서기 (카메라가 얼굴을 다시 보게, 12/1), 처음에 "왕왕왕" 한 번 짖은 뒤 말소리가 나오고, 앞발을 들 때는 짖지 않음 (원래는 앞발마다 짖었는데 말소리를 끊어서 뺌, 12/2)
- 25분째: 원래는 몸을 돌려 빤히 보기였는데, 끄덕이기(내장 `nodding_motion`)도 해 보고 조용히 서서 보는 쪽으로 정함
- 배터리 부족: 고개 갸우뚱(몸 한쪽 낮추기)도 해 봤는데 MechDog는 고개가 따로 없어 엉성해 보여서 엎드림으로 정함
- 32분째 앞발 들기 (11/20): 내장 `handshake`는 한쪽 발만, 발을 까딱까딱함 → `read_all_servo()`로 handshake 중 서보 값을 읽어서 발 드는 데까지만 따라 하고(`paw1`), 좌우를 바꿔 반대쪽 발(`paw2`)도 만듦. 짖기(1초)는 발마다 한 번씩
  - 한쪽씩 천천히 드니 어색해서 멈춤을 줄이고 빠르게 번갈아 들게 바꿈. 4번은 많아서 한쪽·반대쪽 2번만 (`paw_a`, `paw_b`), 짖기도 발마다 한 번. 걷자마자 기울였더니 한 번 넘어져서 서기 자세에서 시작. 반대쪽 발이 15~16도로 더 기울어 쓰러질 뻔해서(한쪽 발은 12도) 반대쪽은 덜 높이 듦. 기울기 센서로 흔들림이 멈추면 시작(`wait_steady`, 걷고 약 1초), 18도 넘게 기울면 바로 발 내림(`play_safe`). 양쪽 동시에 들기는 뒷다리로만 버텨야 해서 넘어질 위험이 커 안 함
  - 반대쪽 발(`paw_b`)은 낮춰도 시연 모드에서 또 쓰러질 뻔함 (걷고 멈춘 자세가 매번 조금씩 달라서) → 32분째는 안정적인 한쪽 발(`paw_a`, 12도)만 2번. `paw_b`는 남겨 두고 멘토링 뒤 다시 다듬기
  - 양쪽 동시에 들기 실험 (11/20, 바닥에서): 뒷다리를 접고 뒷발 앞뒤 서보(ID 3, 7)를 양쪽 방향으로 다 해 봤지만 앞발이 뜨지 않음. 첫 번째는 가슴이 내려앉아 기지개 자세가 됨 → 무게중심이 뒷발 위로 안 옴. ID 3은 2300이 최대라 더 못 당김

&nbsp;

## control 코드에 합치기 (11/20, 조아람·문유나)

`06_개발/control/sit_dog.py`에 동작·소리·표정을 넣는 방법. AI 도구에 "motion README의 합치기 보고 sit_dog.py에 넣어 줘"라고 하면 이 절을 보고 넣으면 된다.

- 11/20에 합칠 때 쓴 안내라 아래 코드는 그때 값이다. **지금 코드는 `control/sit_dog.py`가 기준** (32분째 0.5초 걷기, 말소리를 켜면 발 사이 짖기 없음, 손 기준 20cm, 배터리 장면은 켜고 100분 뒤 · 시연은 반기기 8초 뒤)

**1. MechDog에 Download할 파일 (4개)**

| 파일 | 폴더 |
| --- | --- |
| `dog_faces.py`, `sound_face.py` | `06_개발/sound/` |
| `dog_moves.py`, `motion.py` | `06_개발/motion/` |

- `C:\Hiwonder\code`처럼 영어 경로에 복사해서 Download (한글 경로에서는 편집기가 꺼짐)
- 이상한 `SyntaxError`가 나면 한 번 더 Download → `06_개발/sound/check_files.py`로 모두 `OK`인지 확인
- `sit_dog.py`는 8KB가 넘어서 Download 중에 글자가 빠질 수 있음 → 에러가 나면 다시 Download

**2. 위쪽 import와 setup**

```python
from sound_face import react, say # sound + dot face for a scene
from motion import play, setup, wait_steady, play_safe    # our own motions

mechdog = MechDog()
setup(mechdog)                    # share the same MechDog object (do not make two)
```

- `sound_face.py`는 MP3용으로 `IIC(1)`을 따로 만든다. 초음파가 `IIC(1)`을 따로 만들어도 같이 잘 됨 (11/19 확인)

**3. `on_event` 바꾸기**

지금 `do_action(...)` 자리를 아래처럼 바꾼다. 소리·표정(`react`)을 먼저 부르고 동작을 한다.

```python
def on_event(ev):
    print(ev)
    if ev == "stage1_look":            # 25 min: stand still and look
        react("look")
        play("stand")
    elif ev == "stage2_play_pose":     # 30 min: play pose + stomp
        react("play_pose")
        play("playbow")
        play("stomp", 2)
        play("stand")                  # stand up again so the camera sees the face
    elif ev == "stage3_come_and_paw":  # 32 min: walk 1 s + paw up, both sides
        react("come_and_paw")
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)
        mechdog.move(80, 0)
        time.sleep(WALK_S)             # WALK_S = 1 (11/18 meeting)
        mechdog.move(0, 0)
        wait_steady()                  # tilt sensor: wait until it stops shaking
        play_safe("paw_a", 18)         # one front paw (paw down if tilt > 18 deg)
        say(2)                         # bark again
        play_safe("paw_a", 18)         # same paw again (the other paw tipped over)
    elif ev == "stage4_sulk":          # still ignored
        react("sulk")
        play("down")
    elif ev == "wait_start":           # hand -> lie down and wait
        react("hand")
        play("down")
    elif ev == "wait_end":             # nag again
        react("look")
        play("stand")
    elif ev == "stretch_together":     # user got up: stretch (built-in)
        react("stretch")
        do_action("stretch_oneself", 5)
    elif ev == "greet":                # user came back: wiggle -> lie down
        react("welcome")
        play("welcome")
    elif ev == "got_up_quiet":         # left before nagging: no reaction
        react("wait")
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)
```

**4. 시작할 때 (main loop 바로 전)**

```python
react("wait")      # basic face
play("down")       # lie down while counting
```

**5. 배터리 부족 (기준 전압은 배터리 실측 후)**

- → 11/25 바뀜: 도트 화면을 꽂으면 전압이 늘 같은 값으로 읽혀서, 전압 대신 **켜고 100분 뒤** 배터리 장면 (control 코드 `LOW_BATTERY_MIN = 100`)

```python
LOW_MV = 0         # set after battery test (11/22~23)

if LOW_MV and Hiwonder.Battery_power() < LOW_MV:
    react("battery")   # whine + X_X face
    play("down")       # tired, lie down
```

**6. 손 판단 `read_hand` 바꾸기 (11/23 → 11/24 다시 고침)**

- 11/23: 초음파를 단계별로 재 보니 (`sonar_test.py`, 21번씩) 손이 없어도 실패 값(6553.5)이 나와서 "실패 값 = 손"으로는 구분이 안 됨 → 15cm 안 정상 값만 손으로 봄
- 11/24: 그래도 앞발 뒤 손 대기가 자주 안 먹힘. 손이 잡혔다 끊겼다 해서 "2초 계속"을 못 채움 → **"5초 안에 15cm 안 값이 3번 잡히면 손"**으로 바꿈
  - 손 없이 30번: 15cm 안 값 0번 / 손 10cm 30번: 19번 연속 잡힘 (스피커 끈 뒤)
  - 가만히 대면 1~2초, 작게 쓰다듬어도 됨
- → 11/26 바뀜: 엎드렸을 때는 손이 16~17cm보다 가까이 못 가서 기준을 **20cm**로 늘림 (손 없이 가장 가까운 값은 42cm라 착각 없음, [동작시험표](동작시험표.md) 2-1, control 코드 `HAND_CM = 20`)

```python
HAND_HOLD = 0           # read_hand already needs 3 readings in 5 s

_hits = []
def read_hand():
    try:
        d = sonar.getDistance()
    except Exception:
        d = 0
    t = time.ticks_ms()
    if 0 < d < HAND_CM:             # real reading only, 6553.5 is not a hand
        _hits.append(t)
        print("  sonar", d)
    while _hits and time.ticks_diff(t, _hits[0]) > 5000:
        _hits.pop(0)
    return len(_hits) >= 3          # 3 readings in the last 5 s = hand
```

- 손은 도트 얼굴 앞이 아니라 **파란 초음파 눈 높이** 정면 10cm, 손바닥 펴서
- **손을 너무 흔들지 않기**: 크게 흔들면 손이 눈 앞을 벗어나 안 잡힘. 가만히 대거나 작게 쓰다듬기
- **옆에 켜진 스피커가 있으면 실패 값만 나옴** → 끄거나 치우기 (11/24)
- 카메라 케이블이 초음파 눈 앞으로 내려오면 실패 값만 나옴 → 뒤쪽으로 빼서 고정 (케이블이 초음파 판 위에서 끝나고, 은색 테두리 두 개 앞에는 아무것도 없게)
- 문유나 MechDog에서 손 대기 → 기다려 → 다시 조름 → 두 번째 손 대기 무시(`hand_ignored`)까지 확인 (11/24)

**7. 시연 모드에서 배터리 부족 장면 보여 주기 (11/23 → 11/24 다시 고침)**

`LOW_MV = 0`이면 배터리 장면이 안 나와서 11/21 시연 때 안 보였음. 시연 모드에서는 반기기 2초 뒤에 일부러 띄우고 시연을 끝낸다.
(11/23에는 8초 뒤였는데, 앉은 시간이 반기기 시작부터 세져서 10초째 바라보기와 겹치고 바로 낑낑으로 넘어감)
- → 12/2 바뀜: 팀 시간표에 맞춰 반기기 **8초 뒤**로 (반기기 뒤에는 배터리 장면까지 조르기를 쉬어서 겹치지 않음, control 코드 `BATTERY_DEMO_S = 8`)

```python
BATTERY_DEMO_S = 2      # DEMO only: battery scene this many s after greet, then the demo ends (0 = off)
battery_demo_at = 0     # before the main loop

# in the main loop, instead of the plain for loop:
    for ev in judge.update(face, hand, now):
        on_event(ev)
        if DEMO and BATTERY_DEMO_S and ev == "greet":
            battery_demo_at = time.time() + BATTERY_DEMO_S
    if battery_demo_at and time.time() >= battery_demo_at:
        battery_demo_at = 0
        print("battery low (demo)")
        show_scene("battery")
        move("down")
        print("demo end")
        break
```

- 코드에 한글 금지 (주석, print 포함)
- 합친 뒤 시연 모드로 장면 1~6을 한 번씩 돌려 보고, 어색한 곳은 문유나에게

## 전원만 켜면 시연 시작 (11/21 시연, 12/3 ~ 12/4 영상 촬영)

1. 보드에 `sit_dog.py`와 소리·표정·동작 파일이 정상으로 들어가 있는지 `check_files.py`로 확인
2. `autostart_on.py` Download and Run → `backup saved: main_backup.py`, `main.py -> import sit_dog`가 나오면 성공
3. USB를 빼고 전원을 껐다 켜면 "삐" → 시연 모드 시작
4. 끝나면 꼭 `autostart_off.py` Download and Run → `main.py restored from main_backup.py` (안 하면 앱 조종이 안 됨)

- 켜 둔 동안에는 보드가 재시작될 때마다 `sit_dog`가 돌아감 → 다른 파일을 올릴 때는 정지(■) 먼저
- 문유나 MechDog 원래 `main.py`: 9936글자 (11/20 백업)
- 찾은 것 (11/20): Download and Run으로 실행하면 공장 `main.py`가 먼저 켜져서 뒤에서 초음파를 계속 읽음 (`start_main2` → `getDistance`, `ETIMEDOUT` 에러). `sit_dog`와 초음파를 동시에 읽어서 손 인식이 됐다 안 됐다 했을 수 있음 → `main.py`를 `import sit_dog`로 바꾸면 공장 프로그램이 안 돌아감

&nbsp;

## 서보 번호

화면에서 아래쪽이 머리 쪽이다.

| 다리 | U/D (높이) | B/F (앞뒤) |
| --- | --- | --- |
| 앞 오른쪽 | ID 6 | ID 5 |
| 앞 왼쪽 | ID 2 | ID 1 |
| 뒤 오른쪽 | ID 8 | ID 7 |
| 뒤 왼쪽 | ID 4 | ID 3 |

- U/D 서보는 왼쪽(ID 8, 6)은 숫자를 빼면, 오른쪽(ID 4, 2)은 숫자를 더하면 다리가 접힌다.
- 좌우 숫자 방향이 반대라서 같은 양만큼 반대로 바꿔야 몸이 기울지 않는다.
- U/D는 1100 ~ 1900까지만 입력된다. ID 3은 2300이 최대.

## 자세 값

| 자세 | 시간(ms) | ID 1 | ID 2 | ID 3 | ID 4 | ID 5 | ID 6 | ID 7 | ID 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 서기 | 500 | 2096 | 1621 | 2170 | 1611 | 904 | 1379 | 830 | 1389 |
| 엎드림 | 1000 | 1900 | 1850 | 1900 | 1850 | 1100 | 1150 | 1100 | 1150 |
| 놀자 자세 | 800 | 1796 | 1850 | 2170 | 1511 | 1204 | 1150 | 830 | 1489 |
| 발 구르기: 오른발 | 300 | 1796 | 1850 | 2170 | 1511 | 1404 | 1100 | 830 | 1489 |
| 발 구르기: 왼발 | 300 | 1596 | 1900 | 2170 | 1511 | 1204 | 1150 | 830 | 1489 |
| 반기기: 엉덩이 한쪽 | 250 | 2096 | 1621 | 2170 | 1861 | 904 | 1379 | 830 | 1389 |
| 반기기: 엉덩이 반대쪽 | 250 | 2096 | 1621 | 2170 | 1611 | 904 | 1379 | 830 | 1139 |

- 엎드림 (11/20 바꿈): 내장 `go_prone`(높이 서보를 끝까지 1900/1100)이 더 납작하게 잘 엎드려져서 다리 위치는 그대로 따라 하고, 높이 서보만 50씩 덜 접음. 끝까지 접으면 서보가 뜨거워질 수 있어서 (11/11 경험)
  - 처음 값: 1896, 1850, 2250, 1840, 1104, 1150, 750, 1160
- 왼쪽·오른쪽 짝(ID 1·5, 2·6, 3·7, 4·8)은 더하면 3000 → 오른쪽 값 = 3000 − 왼쪽 값으로 맞추면 좌우 대칭
- 발 구르기: 놀자 자세에서 앞다리가 거의 끝까지 접혀 있어 (ID 2 1850, ID 6 1150) 앞뒤 서보(ID 1, 5)를 200씩 같이 움직임
- 반기기: 뒷다리 높이(ID 4, 8)를 번갈아 250씩 접음. 150은 흔들림이 작아 보여서 250으로 늘림
- 서기 ID 7은 처음 화면에 949로 나왔는데, 다시 연결하니 830으로 읽혔다. 830일 때 ID 3과 좌우 대칭이라 830으로 바꿨다.

## 주의

- 11/11 테스트 중 오른쪽 뒷다리(ID 7, 8) 쪽에서 타는 냄새가 났다. ID 7 값과 케이블 걸림을 확인해야 한다.
- 끌 때는 USB를 먼저 빼고 전원 스위치를 끈다. 반대로 하면 삐삐 소리가 난다.
- Erase All, Save Deviation, Reset Servo는 누르지 않는다.
