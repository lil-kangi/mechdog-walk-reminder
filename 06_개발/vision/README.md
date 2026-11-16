# vision: 얼굴 인식

| 파일 | 내용 |
| --- | --- |
| `face_test.py` | 카메라 앞에 얼굴이 있는지 없는지 출력 창에 찍는 테스트 (실물 확인 전) |

&nbsp;

## 실행 방법

1. 카메라(ESP32-S3 비전 모듈)를 4핀 케이블로 MechDog의 **IIC 1번 포트**에 꽂는다.
2. Hiwonder Python Editor에서 MechDog을 연결(네 번째 아이콘)하고 `face_test.py`를 연다.
3. Download and Run(여섯 번째 아이콘)을 누르고 카메라 앞에 얼굴을 보였다 치웠다 한다.
4. 출력 창에 `FACE x,y,w,h = ...`와 `no face`가 번갈아 나오면 성공이다.

&nbsp;

## 결과가 이상할 때

| 출력 | 원인과 할 일 |
| --- | --- |
| `read error`가 나옴 | 카메라 연결 문제 → 케이블이 IIC 1번 포트에 꽂혔는지 확인 |
| 얼굴을 보여도 `no face`만 나옴 | 카메라에 얼굴 인식 프로그램이 없을 수 있음 → 아래 "카메라 프로그램" 참고 |

&nbsp;

## 카메라와 주고받는 값

| 항목 | 값 |
| --- | --- |
| 카메라 주소 | `0x52` |
| 얼굴 데이터 위치 | `0x01` |
| 받는 값 | 4바이트: x, y, w(너비), h(높이) |
| 얼굴 있음 | w가 0보다 크면 |

&nbsp;

## 카메라 프로그램

- 카메라 모듈 안에 얼굴 인식 프로그램(`FaceDetection.ino`)이 들어 있어야 한다.
- 없으면 Arduino IDE로 카메라에 따로 올린다 (보드: ESP32S3 Dev Module).

&nbsp;

## 참고 자료

- [MechDog 위키 9.4 Face Detection](https://wiki.hiwonder.com/projects/MechDog/en/latest/docs/9.IOT_Expanded_Lesson.html)
- [ESP32-S3 모듈: 다른 컨트롤러와 통신](https://docs.hiwonder.com/projects/ESP32-S3/en/latest/docs/4.Communicate_with_Other_Controllers.html)
