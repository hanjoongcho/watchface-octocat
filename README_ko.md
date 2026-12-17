<p align="center">
  <img src="docs/preview.png" width="300" alt="Octocat Dark">
  <img src="docs/preview-dev.png" width="300" alt="GitHub Dev">
</p>

# 🖤 옥토캣 — 워치페이스 하나, 스타일 둘

**갤럭시 워치7**을 위한 워치페이스 두 개를 APK 하나에 담았습니다. 워치의 **꾸미기**에서 골라
쓸 수 있습니다.

- **Octocat Dark** — GitHub 마크를 안쪽까지 뒤집은 시계. 순수 `#000000` 캔버스 위에 옥토캣
  실루엣을 `#0D1117`로 채우고 2.5 px 은색 실선으로 테두리를 두른 뒤, 시계를 고양이 머리 안에
  앉혔습니다. 핵심은 검정입니다. OLED에서는 마크 바깥의 검정 픽셀이 아예 꺼집니다.
- **GitHub Dev** — 개발자 대시보드. 노트북을 켠 코딩 옥토캣과 한 해의 잔디(커밋 그래프) 위에,
  GitHub 초록으로 터미널 느낌의 정보를 얹었습니다. 날짜, 초록 콜론이 들어간 시계, 배터리, 날씨,
  걸음수와 심박수, 코틀린 코드 한 토막, 읽지 않은 알림 수, `~ $ git commit`.

둘 다 **Watch Face Format(WFF) v2**로 만들어 그림은 시계가 직접 그립니다. APK 안에는 XML과
마크 이미지 두 장, 아이콘 네 개, 폰트 하나가 전부이고 실행 코드는 없습니다. 버전은 **0.2.1**
(`versionCode 5`)입니다.

## 손목 위에 올라가는 것

**Octocat Dark**

| | |
|---|---|
| 📅 **날짜** | 귀 아래에 `12.17 (THU)`, 25 px `#9EAAB9` |
| 🕛 **시계** | 머리 한가운데에 `12:34`, 94 px 흰색, 0을 채운 24시간제 |
| 🔋 **배터리** | 목 부분에 실시간 벡터 게이지 — 셀 안의 막대가 잔량을 따라 줄어듭니다 — 그 아래 `64%`, 28 px 흰색 |
| ❤️ **심박수** | 산호색 하트 + 분당 심박수가 왼쪽 위 테두리를 타고 올라갑니다, 24 px `#9EAAB9` |
| 👣 **걸음수** | 발자국 아이콘 + 오늘의 걸음 수가 오른쪽 아래 테두리를 따라 흐릅니다, 24 px `#9EAAB9` |
| 🌙 **AOD** | 윤곽선은 35%로 어둡게 남고, 게이지·아이콘·숫자는 퇴장, 어두운 회색 시계와 날짜만 검정 위에 남습니다 |

**GitHub Dev**

| | |
|---|---|
| 📅 **날짜** | `12.17 (THU)`, `#5EEAD4` 22 px, 아래에 초록 밑줄 |
| 🕛 **시계** | `10:09`, 58 px 흰색 + 초록 `:` — 시·콜론·분을 세 파트로 나눠 콜론만 색을 가집니다 |
| 🔋 **배터리** | 44 × 30 실시간 게이지 옆에 `82%`(28 px), 셀 아래 `BATTERY` — 헤더가 있던 자리에 얼굴을 엽니다 |
| 🌤 **날씨** | 42 px 실시간 아이콘, `21C` 30 px, 날씨 상태 15 px, 오늘의 `24 / 16` — WFF v2의 `[WEATHER.*]` 그대로. 폰이 날씨를 넘겨주지 않으면 `--` / `No weather`로 조용히 물러납니다 |
| 👣 **걸음 / ❤️ 심박** | `4,662`와 `72`(22 px) 옆에 발자국(28 px)과 산호색 하트(22 px) — 숫자가 무엇인지는 아이콘이 말합니다, Octocat Dark처럼 |
| 💻 **코드** | 노트북 화면 위에 11 px 코틀린 다섯 줄 |
| 🔔 **알림** | 종 아이콘, `[UNREAD_NOTIFICATION_COUNT]`의 읽지 않은 수, `Alerts` |
| ⌨️ **터미널** | `~ $ git commit` + 초록 블록 커서, 그 아래 초록 막대 |
| 🌙 **AOD** | 배경 아트워크가 alpha 75(약 29%)로 어두워지고, 정보는 모두 퇴장, 날짜와 시계만 회색에 `#166534` 콜론으로 남습니다 |

## 워치에서 스타일 바꾸기

1. 현재 워치페이스를 길게 누르고 목록 끝까지 스와이프 → **꾸미기**.
2. 첫 줄이 **Style**이고, 그 안에 **Octocat Dark** 와 **GitHub Dev** 가 있습니다.
3. 하나를 고르고 **확인**. 폰의 **Galaxy Wearable → 워치페이스 → 꾸미기**에도 같은 줄이 나옵니다.

워치페이스가 편집 가능(`watch_face_info.xml`의 `<Editable value="true" />`)으로 신고되어 있어야
꾸미기 화면 자체가 열립니다. 이 값이 없으면 스타일은 APK 안에 들어 있어도 아무도 고를 수 없습니다.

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
   adb install -r watchface-octocat-0.2.1.apk
   ```

5. **워치에서** 현재 워치페이스를 길게 누르고 끝까지 스와이프 → **워치페이스 추가** →
   **Octocat** 선택 → **꾸미기**에서 스타일 선택.

## 직접 빌드하기

```bash
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

서명된 릴리스 APK는 `v*` 태그를 푸시하면 GitHub Actions가 만들고, **Actions → Release APK →
Run workflow**로 필요할 때 직접 돌릴 수도 있습니다. 워크플로는 저장소 시크릿 네 개
(`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`)를 쓰고, 만든 APK의 패키지명과
버전을 로그에 남기고, 서명을 검증하고, 마크 두 장·아이콘·폰트·미리보기가 모두 들어 있는지 확인한
뒤 워크플로 아티팩트와 릴리스 자산으로 함께 올립니다.

## 구조

```
app/src/main/res/raw/watchface.xml        워치페이스 전체: 스타일 전환 + 두 스타일
app/src/main/res/xml/watch_face_info.xml  피커 메타데이터 (미리보기, 편집 가능, 중복 인스턴스 허용)
app/src/main/res/drawable-nodpi/          450 × 450 마크 두 장, 아이콘 네 개, 피커 미리보기
app/src/main/res/font/                    M PLUS Rounded 1c Bold (라틴 서브셋)
tools/gen_assets.py                       마크·아이콘·미리보기 두 장을 다시 그림
tools/check_watchface.py                  XML·리소스 참조·데이터 소스·스타일·레이아웃·XSD 검사
tools/fetch_wff_schema.sh                 공식 WFF v2 XSD를 .wff-schema/로 내려받음
art/octocat-mark-source.jpg               다크 스타일 윤곽선을 따는 기준이 되는 옥토캣 원본
art/octocat-dev-source.png                GitHub Dev 아트워크
```

### 스타일 전환

꾸미기 화면용 선언과 Scene 안의 사용을 한 쌍으로 둡니다.

```xml
<UserConfigurations>
  <ListConfiguration id="style" displayName="Style" defaultValue="dark">
    <ListOption id="dark" displayName="Octocat Dark" />
    <ListOption id="dev"  displayName="GitHub Dev" />
  </ListConfiguration>
</UserConfigurations>
...
<Scene>
  <ListConfiguration id="style">
    <ListOption id="dark"> …다크 스타일… </ListOption>
    <ListOption id="dev">  …GitHub Dev 스타일… </ListOption>
  </ListConfiguration>
</Scene>
```

양쪽의 옵션 id가 같아야 런타임이 고른 값과 그릴 내용을 짝지을 수 있고, `defaultValue`는 그중
하나를 가리켜야 합니다. `displayName`은 문자열 리소스 대신 글자 그대로 넣어 어느 워치에서나 같은
이름으로 보이게 했습니다. 한 스타일에 속한 요소는 모두 그 옵션 안에 있으므로, 두 스타일의 AOD
규칙도 서로 섞이지 않습니다.

### 캔버스

450 × 450 좌표계이고 시스템이 워치 크기에 맞춰 늘립니다. 아래 상자는 모두 폰트의
어센트+디센트인 한 줄 높이이고, 각 `Text`가 말하는 정렬을 그대로 따릅니다.

**Octocat Dark**

| 요소 | 상자 `x / y / w / h` | 들어가는 것 |
|---|---|---|
| 마크 | `0 / 0 / 450 / 450` | `bg_octocat_dark`, 앰비언트에서는 alpha 90(약 35%) |
| 날짜 | `75 / 122 / 300 / 36` | `[MONTH].[DAY] ([DAY_OF_WEEK_S])` 대문자, 25 px, `#9EAAB9` |
| 시계 | `75 / 148 / 300 / 134` | `hh:mm`, 94 px, `#FFFFFF`, `hourFormat="24"` |
| 배터리 게이지 | `0 / 0 / 450 / 450` `PartDraw` | 셀 `205 / 324 / 34 / 24`, 단자 `241 / 331 / 4 / 10`, 실시간 막대 `209 / 328 / 26 / 16` `#FFFFFF` |
| 배터리 | `150 / 352 / 150 / 40` | `[BATTERY_PERCENT]%`, 28 px, `#FFFFFF`, (225, 372) 중심 |
| 하트 아이콘 | `15 / 162 / 28 / 28`, `angle="284"` | `icon_heart`, `#F87171`, r = 202 고리 위 |
| 심박수 | `0 / 0 / 450 / 450` `PartText` | `[HEART_RATE]`, `TextCircular` r = 202, 289–310°, `CLOCKWISE`, 24 px, `#9EAAB9` |
| 발자국 아이콘 | `304 / 387 / 32 / 32`, `angle="332"` | `icon_steps`, `#FFFFFF` / `#D2DCE6`, r = 202 고리 위 |
| 걸음수 | `0 / 0 / 450 / 450` `PartText` | `[STEP_COUNT]`, `TextCircular` r = 202, 145–110°, `COUNTER_CLOCKWISE`, 24 px, `#9EAAB9` |

마크는 그리는 게 아니라 따는 것입니다. `tools/gen_assets.py`가 원본에서 흰 고양이를 임계값으로
분리하고, 몸통을 고리 원 안으로 자른 다음, 세로 중심축(x = 225, 가로 이동 0) 기준으로 1.10배
키우고 36 px 위로 올려 귀와 꼬리가 원형 베젤 안에 들어오게 합니다. 이어서 경계를 스무딩하고
(바이큐빅 확대 → 옅은 블러 → 임계값) 1800 × 1800(4배) 위에 채움과 실선을 그린 뒤 450 × 450으로
평균해 내립니다. 이 마지막 단계 덕분에 실선이 워치 크기에서도 매끈합니다. 그냥 줄이면 테두리가
자글자글해집니다. 테두리 아이콘 둘도 같은 방식으로 4배로 그려 원래 크기(하트 28 × 28, 발자국
32 × 32)로 줄입니다.

**GitHub Dev**

| 요소 | 상자 `x / y / w / h` | 들어가는 것 |
|---|---|---|
| 아트워크 | `0 / 0 / 450 / 450` | `bg_octocat_dev`, 앰비언트에서는 alpha 75(약 29%) |
| 배터리 게이지 | `0 / 0 / 450 / 450` `PartDraw` | 셀 `110 / 56 / 44 / 30`, 단자 `155 / 66 / 5 / 12`, 실시간 막대 `116 / 62 / 32 / 18` |
| 배터리 | `168 / 52 / 80 / 40` | `[BATTERY_PERCENT]%`, 28 px, `BATTERY`는 `110 / 92 / 100 / 18`, 12 px `#7E8B99` |
| 날씨 아이콘 | `258 / 54 / 42 / 42` | `icon_weather`, 구름 뒤의 해 |
| 기온 | `306 / 56 / 80 / 44` | `[WEATHER.TEMPERATURE]` + `[WEATHER.TEMPERATURE_UNIT]`에 따른 `C`/`F`, 30 px |
| 날씨 상태 | `306 / 100 / 100 / 22` | `[WEATHER.CONDITION_NAME]`, 15 px `#9EAAB9` |
| 최고/최저 | `306 / 122 / 100 / 19` | `[WEATHER.DAYS.0.TEMPERATURE_HIGH] / …_LOW`, 13 px `#7E8B99` |
| 날짜 | `62 / 118 / 190 / 34` | `12.17 (THU)`, 22 px `#5EEAD4`, 밑줄 `62,152 → 193,152` `#22C55E` |
| 시계 | 시 `62 / 158 / 78 / 84` `align="END"`, 콜론 `140 / 158 / 24 / 84`, 분 `164 / 158 / 78 / 84` `align="START"` | 58 px 흰색, 초록 `:` |
| 걸음수 아이콘 | `26 / 255 / 28 / 28` | `icon_steps`, 회전 없이, 숫자와 같은 높이 |
| 걸음수 | `62 / 252 / 100 / 34` | `numberFormat("#,###", [STEP_COUNT])`, 22 px |
| 심박수 아이콘 | `130 / 258 / 22 / 22` | `icon_heart`, 회전 없이, 숫자와 같은 높이 |
| 심박수 | `158 / 252 / 60 / 34` | `[HEART_RATE]`, 22 px |
| 코드 | `246 / 158+i·15 / 150 / 18`, i = 0…4 | 11 px 다섯 줄 |
| 알림 | 알약 `62 / 344 / 120 / 34` | `icon_bell` `72 / 353`, `[UNREAD_NOTIFICATION_COUNT]`, `Alerts` |
| 터미널 | 알약 `192 / 344 / 152 / 34` | `~ $ git commit`, 14 px `#22C55E`, 커서 `306 / 351 / 8 / 18`, 초록 막대 `176 / 394 / 98 / 4` |

### 포맷 때문에 해야 했던 것들

- **`hh`이지 `HH`가 아닙니다.** WFF v2 스키마는 시간 패턴을 `(h{1,2}):m{1,2}`로 받습니다. 0을
  채운 24시간제는 `format="hh:mm"` + `hourFormat="24"`입니다. 스키마는 `hh`나 `mm` 하나만도
  받기 때문에, GitHub Dev의 시계는 세 파트로 나눴습니다. 시는 오른쪽 정렬 상자에, 콜론은 가운데
  정렬 상자에, 분은 왼쪽 정렬 상자에 둡니다. 이렇게 나누면 숫자는 그대로 두고 콜론만 초록으로
  칠할 수 있고, 시가 몇 시든 양쪽 숫자 위치도 흔들리지 않습니다.
- **배터리는 그리는 것이고, 움직입니다.** 늘였다 줄일 아이콘이 없으니 게이지는 `PartDraw`입니다 —
  셀은 테두리 있는 `RoundRectangle`, 단자와 막대는 채운 `RoundRectangle`이고, 막대의 `width`는
  `Transform`입니다: `clamp(26 * clamp([BATTERY_PERCENT], 0, 100) / 100.0, 2, 26)` (셀이 44 × 30인
  GitHub Dev는 `32`와 `2, 32`). `clamp`가 두 번인 이유는, 안쪽은 이상한 값을 범위 안에 가두고
  바깥쪽은 2 px짜리 최소 막대를 남겨 0%에서도 게이지로 읽히게 하기 때문입니다. 도형은 캔버스 절대 좌표를 쓰고 `PartDraw`는 캔버스 전체를
  덮으므로, 렌더러가 파트 원점을 어떻게 잡든 그림은 같습니다.
- **테두리의 두 숫자는 원을 따라갑니다.** 글자를 휘는 방법은 `TextCircular`뿐이고, 0°가 12시
  방향입니다. 심박수는 289–310°를 `CLOCKWISE`로(글자 위쪽이 바깥을 향해 숫자가 위로 읽힙니다),
  걸음수는 145–110°를 `COUNTER_CLOCKWISE`로(위쪽이 안을 향해, 곡선에 매달려 뒤집히지 않고 바로
  서서 읽힙니다) 돕니다. 둘 다 귀 앞에서 멈춥니다. 마크가 1.10배라 315° 근처에서 은색 테두리가
  r = 200까지 올라와 숫자를 가로지르기 때문입니다.
- **날씨는 약속이 아니라 조건입니다.** `[WEATHER.IS_AVAILABLE]`을 `<Condition>`에서 먼저 확인하고,
  살아 있는 값은 `Compare` 가지에서, 폰이 날씨를 아직 넘겨주지 않았을 때는 `<Default>` 가지에서
  어두운 `--`와 `No weather`를 그립니다. 이 확인 없이 `[WEATHER.TEMPERATURE]`를 읽으면 6월 오후에
  `0C`가 뜨는 워치페이스가 됩니다. 최고·최저는 오늘 값인 `WEATHER.DAYS.0.*`에서 읽습니다. v2
  스키마와 데이터 소스 문서가 같이 쓰는 표기입니다.
- **앰비언트는 복제본입니다.** `Variant`로 바꿀 수 있는 속성이 몇 개로 한정돼 있어서, 밝은 요소마다
  `Variant target="alpha" value="0"`으로 내리거나 `AMBIENT`에서 `alpha="255"`로 바뀌는 쌍둥이를
  둡니다. 다크 스타일의 마크는 alpha 90(약 35%), GitHub Dev 아트워크는 alpha 75(약 29%)로
  어두워지고, 다크 스타일은 시계가 `#7E8B99`, 날짜가 `#55606C`, GitHub Dev는 둘 다 `#7E8B99`에
  콜론이 `#166534`가 됩니다. 그 밖의 요소는 모두 꺼지므로, AOD에서 OLED에 대시보드가 타는 일이
  없습니다.

```bash
python3 tools/gen_assets.py                    # 마크·아이콘·미리보기 두 장 다시 그리기
tools/fetch_wff_schema.sh                      # 한 번만: 공식 WFF v2 XSD를 .wff-schema/로
python3 tools/check_watchface.py               # 참조·폰트·데이터 소스·스타일·레이아웃·XSD 검사
```

`check_watchface.py`는 숫자에 `%s`를 썼거나(반대로 문자열에 `%d`), APK에 들어가지만 아무도 그리지
않는 드로어블이 있거나, 스타일 설정과 Scene의 옵션 id가 어긋나거나, 게이지가
`[BATTERY_PERCENT]` `Transform`을 잃었거나, 밝은 요소에 `AMBIENT` 쌍둥이가 빠졌거나,
`watchface.xml`의 상자·고리 각도·게이지/알약 도형·정렬·폰트 크기가 각 미리보기를 그리는 좌표와
어긋나도 실패합니다. Pillow와 numpy가 필요합니다.

## 크레딧

- **폰트:** [M PLUS Rounded 1c Bold](https://github.com/coz-m/MPLUS_FONTS), SIL Open Font
  License 1.1 — [`docs/OFL-MPLUSRounded1c.txt`](docs/OFL-MPLUSRounded1c.txt). APK를 줄이려고
  라틴 문자로 서브셋했고, 한글 요일처럼 라틴 밖 글자가 필요하면 워치 기본 폰트로 대체되므로
  날짜는 워치에 설정된 언어로 그대로 읽힙니다.
- **옥토캣**은 GitHub의 상표입니다. 이 워치페이스는 비상업적 팬메이드이며 GitHub와
  제휴·후원·보증 관계가 없습니다. 판매하지 마세요.
- **코드와 XML:** 이 저장소와 같은 GPL-3.0.
