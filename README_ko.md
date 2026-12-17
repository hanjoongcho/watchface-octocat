<img src="docs/preview.png" width="320" alt="Octocat Dark 워치페이스">

# 🖤 Octocat Dark

**갤럭시 워치7**을 위해 GitHub 마크를 안쪽까지 뒤집은 워치페이스. 순수 `#000000` 캔버스 위에
옥토캣 실루엣을 정중앙 축 기준 1.10배로 키워 `#0D1117`로 채우고 2.5 px 은색 실선으로 테두리를
두른 뒤, 시계를 고양이 머리 안에 앉혔습니다. **Watch Face Format(WFF) v2**로 만들었기 때문에
그림은 시계가 직접 그립니다. APK 안에는 XML과 마크·아이콘·미리보기 PNG, 폰트 하나가 전부이고
실행 코드는 없습니다.

핵심은 검정입니다. OLED에서는 마크 바깥의 검정 픽셀이 아예 꺼지므로, 켜져 있는 건 은색 테두리와
날짜, 시계, 목 부분의 아이콘·숫자 세 줄뿐입니다. 번쩍이지도, 잔상이 남지도 않고, 밤에는 어두운
화면 위의 가는 윤곽선 하나로 보입니다.

## 손목 위에 올라가는 것

| | |
|---|---|
| 📅 **날짜** | 귀 아래에 `THU DEC 17`, 25 px `#9EAAB9` |
| 🕛 **시계** | 머리 한가운데에 `12:34`, 94 px 흰색, 0을 채운 24시간제 |
| 🔋 **배터리** | 목 부분에 배터리 아이콘 + `64%`, 21 px 흰색 |
| 👣 **걸음수** | 걸음 아이콘 + 오늘의 걸음 수, 21 px `#9EAAB9` |
| ❤️ **심박수** | 산호색 하트 아이콘 + 분당 심박수, 21 px `#9EAAB9` |
| 🌙 **AOD** | 윤곽선은 35%로 어둡게 남고, 아이콘·숫자는 퇴장, 어두운 회색 시계와 날짜만 검정 위에 남습니다 |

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
   adb install -r watchface-octocat-0.1.2.apk
   ```

5. **워치에서** 현재 워치페이스를 길게 누르고 끝까지 스와이프 → **워치페이스 추가**
   → **Octocat Dark** 선택.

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
app/src/main/res/raw/watchface.xml        워치페이스 전체: 마크, 날짜, 시계, 지표
app/src/main/res/xml/watch_face_info.xml  피커 메타데이터 (미리보기, 중복 인스턴스 허용)
app/src/main/res/drawable-nodpi/          450 × 450 마크, 18 × 18 아이콘 셋과 피커 미리보기
app/src/main/res/font/                    M PLUS Rounded 1c Bold (라틴 서브셋)
tools/gen_assets.py                       마크·아이콘·미리보기를 다시 그림
tools/check_watchface.py                  XML·리소스 참조·데이터 소스·레이아웃·XSD 검사
tools/fetch_wff_schema.sh                 공식 WFF v2 XSD를 .wff-schema/로 내려받음
art/octocat-mark-source.jpg               윤곽선을 따는 기준이 되는 옥토캣 원본
```

캔버스는 **450 × 450** 좌표계이고 시스템이 워치 크기에 맞춰 늘립니다. 아래 상자는 모두 폰트의
어센트+디센트인 한 줄 높이에, 글자가 놓일 지점을 중심으로 잡았습니다. 렌더러가 줄을 상자 가운데에
두든 위에 붙이든 글자는 같은 자리에 옵니다:

| 요소 | 상자 `x / y / w / h` | 들어가는 것 |
|---|---|---|
| 마크 | `0 / 0 / 450 / 450` | `bg_octocat_dark`, 앰비언트에서는 alpha 90(약 35%)으로 어둡게 표시 |
| 날짜 | `75 / 122 / 300 / 36` | `[DAY_OF_WEEK_S] [MONTH_S] [DAY]` 대문자, 25 px, `#9EAAB9` |
| 시계 | `75 / 148 / 300 / 134` | `hh:mm`, 94 px, `#FFFFFF`, `hourFormat="24"` |
| 배터리 아이콘 | `183 / 317 / 18 / 18` | `icon_battery`, `#D2DCE6` |
| 배터리 | `207 / 311 / 120 / 30` | `[BATTERY_PERCENT]%`, 21 px, `#FFFFFF`, 왼쪽 정렬 |
| 걸음 아이콘 | `183 / 349 / 18 / 18` | `icon_steps`, `#9EAAB9` |
| 걸음수 | `207 / 343 / 120 / 30` | `[STEP_COUNT]`, 21 px, `#9EAAB9`, 왼쪽 정렬 |
| 하트 아이콘 | `183 / 381 / 18 / 18` | `icon_heart`, `#F87171` |
| 심박수 | `207 / 375 / 120 / 30` | `[HEART_RATE]`, 21 px, `#9EAAB9`, 왼쪽 정렬 |

마크는 그리는 게 아니라 따는 것입니다. `tools/gen_assets.py`가 원본에서 흰 고양이를 임계값으로
분리하고, 몸통을 고리 원 안으로 자른 다음, 세로 중심축(x = 225, 가로 이동 0) 기준으로 1.10배
키우고 36 px 위로 올려 귀와 꼬리가 원형 베젤 안에 들어오게 합니다. 이어서 경계를 스무딩하고
(바이큐빅 확대 → 옅은 블러 → 임계값) 1800 × 1800(4배) 위에 채움과 실선을 그린 뒤
450 × 450으로 평균해 내립니다. 이 마지막 단계 덕분에 실선이 워치 크기에서도 매끈합니다.
그냥 줄이면 테두리가 자글자글해집니다. 아이콘 셋도 같은 방식으로 4배로 그려 18 × 18로 줄입니다.

### 포맷 때문에 해야 했던 두 가지

- **`hh`이지 `HH`가 아닙니다.** WFF v2 스키마는 시간 패턴을 `(h{1,2}):m{1,2}`로 받습니다.
  0을 채운 24시간제 시간은 `format="hh:mm"` + `hourFormat="24"`로 씁니다.
- **앰비언트는 복제본입니다.** `Variant`로 바꿀 수 있는 속성이 몇 개로 한정돼 있어서, 밝은 요소마다
  `AMBIENT`에서 `alpha="0"`인 쌍둥이를 두고 `alpha="255"`로 바꿔 끼웁니다. AOD에서는 시계가
  `#7E8B99`, 날짜가 `#55606C`로 어두워지고, 아이콘·지표 숫자는 `Variant target="alpha"`로
  사라집니다. 마크는 alpha 90(약 35%)으로 어두워져 은색 윤곽선이 AOD에서도 은은하게 남습니다.

```bash
python3 tools/gen_assets.py                    # 마크와 미리보기 두 장 다시 그리기
tools/fetch_wff_schema.sh                      # 한 번만: 공식 WFF v2 XSD를 .wff-schema/로
python3 tools/check_watchface.py               # 참조·폰트·데이터 소스·레이아웃·XSD 검사
```

`check_watchface.py`는 숫자에 `%s`를 썼거나(반대로 문자열에 `%d`), APK에 들어가지만 아무도 그리지
않는 드로어블이 있거나, `watchface.xml`의 상자가 미리보기를 그리는 좌표와 어긋나도 실패합니다.
Pillow와 numpy가 필요합니다.

## 크레딧

- **폰트:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS), SIL Open Font
  License 1.1 — [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt). APK를 줄이려고
  라틴 문자로 서브셋했고, 한글 요일처럼 라틴 밖 글자가 필요하면 워치 기본 폰트로 대체되므로
  날짜는 워치에 설정된 언어로 그대로 읽힙니다.
- **옥토캣**은 GitHub의 상표입니다. 이 워치페이스는 비상업적 팬메이드이며 GitHub와
  제휴·후원·보증 관계가 없습니다. 판매하지 마세요.
- **코드와 XML:** 이 저장소와 같은 GPL-3.0.
