<img src="docs/preview.png" width="320" alt="Octocat Chalkboard 워치페이스">

# 🖍️ Octocat Chalkboard

**갤럭시 워치7**을 위한 칠판 낙서 워치페이스. 손으로 그린 그림 한 장, 멀리서도 읽히는 큰 시계,
그리고 코드는 한 줄도 없습니다. **Watch Face Format(WFF) v2**로 만들었기 때문에 그림은 시계가
직접 그립니다. APK 안에는 XML과 PNG, 폰트 두 개가 전부입니다.

순수 `#000000` 위에 흰 분필. 오른쪽 아래에서는 옥토캣이 커피를 옆에 두고 노트북을 두드리고,
왼쪽 가장자리에는 날짜를 담은 삐뚤빼뚤한 상자 세 개가 세로로 쌓여 있습니다. 발자국과 별,
커밋 그래프가 베젤을 따라 흩어져 있습니다. 배경이 진짜 검정이라 OLED에서는 그 픽셀이 아예 꺼집니다.

## 손목 위에 올라가는 것

| | |
|---|---|
| 🕛 **시계** | 시를 위, 분을 아래로 아주 크게 두 줄. M PLUS Rounded 1c Bold 108 px, 0을 채운 24시간제. 분 옆에 초 |
| 📅 **날짜** | 그림 속 상자에 분필로: 위 상자에 `THU`, 가운데 상자에 `DEC`, 점선 상자에 날짜 |
| 🔋 **배터리** | 옥토캣 왼쪽 작은 세로 줄의 맨 위, 분필 배터리 아이콘과 함께 |
| 👣 **걸음수** | 그 줄 가운데, Wear OS 센서에서 바로 받은 오늘의 걸음 수 |
| ❤️ **심박수** | 그 줄 맨 아래, 실시간 bpm. 센서가 아직이면 `--` |
| 🌙 **AOD** | 칠판·초·지표 세 줄은 퇴장, 어두운 회색 시계와 날짜만 검정 위에 남습니다 |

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
   → **Octocat Chalkboard** 선택.

## 직접 빌드하기

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

서명된 릴리스 APK는 `v*` 태그를 푸시하면 GitHub Actions가 만들고, **Actions → Release APK →
Run workflow**로 필요할 때 직접 돌릴 수도 있습니다. 워크플로는 저장소 시크릿 네 개
(`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`)를 사용하고, APK를
워크플로 아티팩트와 릴리스 자산으로 함께 올립니다.

## 구조

```
app/src/main/res/raw/watchface.xml        워치페이스 전체: 칠판, 날짜, 시계, 지표
app/src/main/res/xml/watch_face_info.xml  피커 메타데이터 (미리보기, 중복 인스턴스 허용)
app/src/main/res/drawable-nodpi/          450 × 450 칠판, 분필 아이콘 세 개, 미리보기
app/src/main/res/font/                    M PLUS Rounded 1c Bold + Patrick Hand (라틴 서브셋)
tools/gen_assets.py                       배경·아이콘·미리보기 재생성
tools/check_watchface.py                  XML·리소스 참조·데이터 소스·캔버스 크기 검사
art/chalk-bg-source.png                   좌표를 재는 기준이 되는 분필 원본
```

캔버스는 **450 × 450** 좌표계이고 시스템이 워치 크기에 맞춰 늘립니다. 아래 좌표는 모두 그림 위에서
직접 잰 값이라, 글자가 그려진 상자 한가운데에 놓이고 분필 선을 건드리지 않습니다:

| 요소 | 그림 위의 상자 | 들어가는 것 |
|---|---|---|
| 요일 | `58 / 54 / 103 / 91` | `THU`, Patrick Hand 46 px |
| 월 | `26 / 156 / 61 / 59` | `DEC`, Patrick Hand 30 px |
| 일 | `17 / 228 / 86 / 74` | `17`, M PLUS Rounded 56 px |
| 시 | `161 / 19 / 170 / 152` | `hh`, M PLUS Rounded 108 px, `hourFormat="24"` |
| 분 | `161 / 106 / 170 / 152` | `mm`, M PLUS Rounded 108 px |
| 초 | `310 / 188 / 60 / 40` | `:ss`, M PLUS Rounded 26 px |
| 배터리 줄 | 아이콘 26 × 26, `126 / 236`, 값은 `160`부터 | `[BATTERY_PERCENT]%`, 28 px |
| 걸음수 줄 | 아이콘 26 × 26, `126 / 276`, 값은 `160`부터 | `[STEP_COUNT]`, 28 px |
| 심박수 줄 | 아이콘 26 × 26, `126 / 316`, 값은 `160`부터 | `round([HEART_RATE])`, 없으면 `--`, 28 px |

일부러 비워 둔 자리: 옥토캣이 `x 275..432, y 225..406`을 차지하므로 시계는 `y 224`, 초는 `y 218`에서
멈추고 지표 줄은 `x 248`에서 끝납니다.

### 포맷 때문에 해야 했던 두 가지

- **`hh`이지 `HH`가 아닙니다.** WFF v2 스키마는 `TimeText/@format`에 `h`/`m`/`s`만 받습니다.
  `[HOUR_0_23_Z]`가 주는 0을 채운 24시간제 시는 `format="hh"` + `hourFormat="24"`로 씁니다.
- **앰비언트는 복제본입니다.** `Variant`로 바꿀 수 있는 속성이 몇 개로 한정돼 있어서, 밝은 요소마다
  `AMBIENT`에서 `alpha="0"`인 쌍둥이를 두고 `alpha="255"`와 어두운 `#9A9A9A`로 바꿔 끼웁니다.
  칠판·초·지표는 `Variant target="alpha"`로 그냥 사라집니다.

```bash
python3 tools/gen_assets.py                    # 칠판, 아이콘, 미리보기
python3 tools/check_watchface.py               # 참조·폰트·데이터 소스·캔버스 검사
python3 tools/check_watchface.py --schema path/to/watchface.xsd   # 공식 WFF XSD까지 검증
```

## 크레딧

- **폰트:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS)와
  [Patrick Hand](https://fonts.google.com/specimen/Patrick+Hand), 모두 SIL Open Font License 1.1 —
  [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt),
  [`docs/OFL-PatrickHand.txt`](docs/OFL-PatrickHand.txt). APK를 줄이려고 둘 다 라틴 문자로
  서브셋했고, 한글 요일처럼 라틴 밖 글자가 필요하면 워치 기본 폰트로 대체됩니다.
- **옥토캣**은 GitHub의 상표입니다. 이 워치페이스는 비상업적 팬메이드이며 GitHub와
  제휴·후원·보증 관계가 없습니다. 판매하지 마세요.
- **코드와 XML:** 이 저장소와 같은 GPL-3.0.
