<img src="docs/preview.png" width="320" alt="Octocat Pixel 워치페이스">

# 👾 Octocat Pixel

**갤럭시 워치7**을 위한 픽셀아트 워치페이스. 코드는 한 줄도 없고, 배터리를 축내지도 않습니다.
450 × 450 좌표계를 의도적으로 각지게 채웠습니다. **Watch Face Format(WFF) v2**로 만들었기 때문에
그림은 시계가 직접 그립니다. APK 안에는 XML과 PNG, 폰트만 들어 있습니다.

## 손목 위에 올라가는 것

| | |
|---|---|
| 🕛 **시계** | 24시간제, 실크스크린 픽셀 폰트. 옆에서 초가 초록색으로 흐릅니다 |
| 📅 **날짜** | `THU DEC 17`, 대문자로 담백하게 |
| 🐙 **마스코트** | 노트북을 두드리는 코딩 옥토캣. 왼쪽 GitHub 다크 카드 안에 |
| 🔋 **배터리** | 오른쪽 세로 줄의 맨 위. 50% 아래면 노랑, 15% 아래면 빨강 |
| 👣 **걸음수** | 세로 줄 가운데, Wear OS 센서에서 바로 받은 오늘의 걸음 수 |
| ❤️ **심박수** | 세로 줄 맨 아래, 실시간 bpm. 센서가 아직이면 `--` |
| 🌙 **AOD** | 카드·마스코트·지표 세 줄·초는 퇴장, 어두운 시계와 날짜만 남습니다 |

## 필요한 것

- 갤럭시 워치7, 또는 **Wear OS 5 이상** 아무 워치 (WFF 버전 2, `minSdk 34`)
- 직접 설치하려면: `adb`가 있는 PC, 워치와 PC가 같은 Wi-Fi

## 무선 ADB로 설치하기

1. **워치에서** 개발자 모드를 켭니다: `설정 → 워치 정보 → 소프트웨어 정보`에서
   **소프트웨어 버전**을 다섯 번 탭.
2. `설정 → 개발자 옵션 → 무선 디버깅`을 **켭니다**.
3. **새 기기와 페어링**을 누르고 그 화면을 닫지 마세요. **페어링 IP:포트**와 6자리 코드가 나옵니다.
   앞 화면에는 연결용 **IP:포트**가 따로 보입니다.
4. **PC에서:**

   ```bash
   adb pair 192.168.0.42:37251      # 6자리 코드를 입력
   adb connect 192.168.0.42:40001   # 무선 디버깅 화면의 포트
   adb install -r watchface-octocat-0.1.0.apk
   ```

5. **워치에서** 현재 워치페이스를 길게 누르고 끝까지 스와이프 → **워치페이스 추가**
   → **Octocat Pixel** 선택.

## 직접 빌드하기

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

서명된 릴리스 APK는 `v*` 태그를 푸시하면 GitHub Actions가 만듭니다. 워크플로는 저장소 시크릿
네 개(`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`)를 사용하고,
APK를 릴리스 자산으로 올립니다.

## 구조

```
app/src/main/res/raw/watchface.xml        워치페이스 전체: 씬, 시계, 마스코트 카드, 지표
app/src/main/res/xml/watch_face_info.xml  피커 메타데이터 (미리보기, 중복 인스턴스 허용)
app/src/main/res/drawable-nodpi/          마스코트와 32 × 32 픽셀 아이콘 (밀도 스케일 없음)
app/src/main/res/font/                    실크스크린 레귤러/볼드
tools/gen_assets.py                       모든 PNG와 docs/preview.png 재생성
tools/check_watchface.py                  XML·리소스 참조·데이터 소스 이름 검증
art/mascot-source.png                     에셋을 잘라낸 마스코트 원본
```

캔버스는 **450 × 450** 좌표계이고 시스템이 워치 크기에 맞춰 늘립니다. 위치를 옮길 때 참고할 좌표:

| 요소 | x / y / w / h |
|---|---|
| 날짜 | `0 / 40 / 450 / 32`, 26 px |
| 시계 | `0 / 70 / 450 / 95`, 64 px 볼드 |
| 초 | `352 / 140 / 48 / 32`, 22 px |
| 마스코트 카드(왼쪽) | `54 / 184 / 196 / 176` (3 px `#30363D` 테두리) |
| 마스코트 이미지 | `68 / 188 / 168 / 168` |
| 배터리 줄 | 아이콘 32 × 32, `264 / 198`, 값은 `304`부터 |
| 걸음수 줄 | 아이콘 32 × 32, `264 / 262`, 값은 `304`부터 |
| 심박수 줄 | 아이콘 32 × 32, `264 / 326`, 값은 `304`부터 |

팔레트: `#0D1117` 배경 · `#04070D` 패널 · `#30363D` 테두리 · `#F0F6FC` 본문 ·
`#8B949E` 보조 · `#3FB950` 초록 · `#D29922` 노랑 · `#F85149` 빨강 · `#58A6FF` 파랑.

에셋은 원래 픽셀 격자에서 만들고 **NEAREST**로 확대합니다. 워치에서 흐려지는 일은 없습니다.

```bash
python3 tools/gen_assets.py                    # 마스코트, 아이콘, 미리보기
python3 tools/check_watchface.py               # 참조·폰트·데이터 소스 검사
python3 tools/check_watchface.py --schema …    # 공식 WFF XSD까지 있으면 스키마 검증
```

## 크레딧

- **폰트:** [Silkscreen](https://github.com/googlefonts/silkscreen) by Jason Kottke,
  SIL Open Font License 1.1 — [`docs/OFL-Silkscreen.txt`](docs/OFL-Silkscreen.txt).
- **옥토캣**은 GitHub의 상표입니다. 이 워치페이스는 비상업적 팬메이드이며 GitHub와
  제휴·후원·보증 관계가 없습니다. 판매하지 마세요.
- **코드와 XML:** 이 저장소와 같은 GPL-3.0.
