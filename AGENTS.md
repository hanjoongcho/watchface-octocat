# AGENTS.md

Working rules for AI agents that read, change or document this repository — Claude, Codex, Copilot, Cursor, Gemini and any other assistant. It is the entry point that says **where each rule lives** rather than restating the rules themselves.

## 1. The repository is the single source of truth

The Markdown documents committed in this repository are the **single source of truth (SSOT)** of the project. What the watch face is, which styles it ships, what each element's box, ink and arc are, how the assets are generated, how the face is installed and how a release is made are decided in these files, which travel with the source.

The documents sit on two levels, and only the first one is the source:

- **SSOT — the canonical documents (1.1).** `README.md`, `README_ko.md` and the English/Korean pairs under `docs/`. A rule, a version, a coordinate, a colour or a decision is defined here and nowhere else. The watch face itself is defined by the sources these documents describe — `app/src/main/res/raw/watchface.xml`, `tools/gen_assets.py`, `tools/check_watchface.py`, `app/build.gradle.kts` and `.github/workflows/release-apk.yml`; when a document and those files disagree, the document is corrected to match the files.
- **Derived and guidance documents (1.2).** `AGENTS.md` and the GitHub Wiki. They keep to the SSOT and cite or link it wherever they need one of its rules or values, and they may freely define what it leaves open — how a task is carried out, checklists, working methods — as long as that does not contradict it. They never become the place where a fact owned by the SSOT is decided: when the two disagree, the SSOT is right and the guidance document is corrected.

`AGENTS.md` lies in the root but is guidance, not source. What it carries is where a rule lives and how to follow it, and it points at the SSOT for the rule itself.

### 1.1 SSOT documents

| Repository document | What it is the source of |
| --- | --- |
| `README.md`, `README_ko.md` | English and Korean README: what the watch face is, the three styles, AOD, download, install summary, documentation links, credits |
| `docs/styles-and-specs.en.md`, `docs/styles-and-specs.ko.md` | Style reference in English and Korean: element tables with px sizes and hex inks, 450 × 450 canvas coordinates, ring arcs, palettes, the mark and icon pipeline, AOD, and the layout tuning of 0.2.5 – 0.2.12 |
| `docs/architecture-and-build.en.md`, `docs/architecture-and-build.ko.md` | WFF v2 structure and the style switch, format constraints, `tools/gen_assets.py`, `tools/check_watchface.py`, the official XSD, local builds and the GitHub Actions release workflow |
| `docs/watch-installation.en.md`, `docs/watch-installation.ko.md` | Wireless ADB installation, adding the face and switching styles, phone-only options, updates and building from source |
| `docs/release-history.en.md`, `docs/release-history.ko.md` | `0.1.0` → `0.2.12` version by version — date, versionCode, commit, highlights — and the GitHub Release assets |
| `docs/OFL-MPLUSRounded1c.txt` | The font's SIL Open Font License 1.1 |
| `docs/preview.png`, `docs/preview-dev.png`, `docs/preview-dev-mono.png`, `docs/preview-aod-dark.png`, `docs/preview-aod-dev.png`, `docs/preview-aod-dev-mono.png` | The six 540 × 540 Galaxy Watch 7 mockups the READMEs show (three interactive faces and their three AOD previews) |
| `app/src/main/res/raw/watchface.xml` | The watch face itself: the `style` list configuration and every element, ink, condition, transform and ambient variant of the three styles |
| `app/src/main/res/` (`drawable-nodpi/`, `font/`, `xml/`, `values/`) | The packaged assets: 3 marks, 9 icons, the 450 × 450 picker preview, `mplus_rounded_bold.ttf`, `watch_face_info.xml` and `strings.xml` |
| `art/` | Source artwork the generated marks and dashboards are derived from |
| `tools/gen_assets.py`, `tools/check_watchface.py`, `tools/fetch_wff_schema.sh` | Layout constants, asset and preview generation, the automated checker and the WFF v2 XSD fetch |
| `app/build.gradle.kts`, `.github/workflows/release-apk.yml` | Version (`0.2.12` / versionCode `16`), signing and the signed-APK release workflow |

### 1.2 Derived and guidance documents

| Document | What it does |
| --- | --- |
| `AGENTS.md` | This file: the map of where each rule lives, and the order to follow before a change (section 4) |
| GitHub Wiki | A reader-facing mirror of the SSOT documents, kept behind them (section 2) |

## 2. The GitHub Wiki is a mirror, not the source

- The wiki (`watchface-octocat.wiki`) is a separate git repository that only GitHub serves. It is not in a clone, in a release tarball or offline, so it never reaches someone reading the code offline.
- Read it as a reader-facing summary of the repository documents, and expect it to lag behind them. Each wiki page links back to its canonical file under `docs/`.
- When a wiki page and a repository document disagree, the repository document wins and the wiki is corrected — not the other way round.
- Never record a project rule, a coordinate, an ink or a release decision **only** on the wiki. Change the repository document first and carry the change to the matching wiki page afterwards, or say in the change that the wiki still needs it.

## 3. Documentation rules

- `README.md` (English) and `README_ko.md` (Korean) are kept one-to-one. A change to one is made to the other in the same change, with the same sections, links and images in both.
- Every `docs/*.en.md` is paired with `docs/*.ko.md` the same way: same headings, tables, numbers, links to images and version literals, in the same order.
- Link instead of copying. A rule has one home (the table in section 1) and other documents point at it; when a rule moves, update the pointer rather than leaving two versions behind.
- Every coordinate, px size, hex ink and version literal in a document must match `app/src/main/res/raw/watchface.xml`, `tools/gen_assets.py` and `app/build.gradle.kts`. The current version is `0.2.12` (`versionCode 16`).
- The watch face is a pure **Watch Face Format (WFF) v2** bundle for Wear OS 5+ (`android:hasCode="false"`, `enableKotlin = false`, `minSdk 34`, 450 × 450 circular canvas). Do not describe it as a normal Android app with Kotlin code or a phone companion.
- `docs/preview*.png` are generated by `tools/gen_assets.py` in the Galaxy Watch 7 mockup frame. Do not hand-edit generated PNGs or the previews; change the layout or the generator and regenerate.
- The picker preview `app/src/main/res/drawable-nodpi/preview.png` stays the raw 450 × 450 canvas; only `docs/preview*.png` are framed in the watch body.
- The source of truth for how things actually work is the code and tooling. A docs-only change does not need a Gradle build or CI run; a watch face or asset change does.

## 4. Before you commit a change

1. Read the document that owns the area you are touching — `docs/styles-and-specs.*` for layout, inks and AOD, `docs/architecture-and-build.*` for XML, tools and CI, `docs/watch-installation.*` for install steps, `docs/release-history.*` for versions.
2. **Documentation-only change:** keep the English/Korean pairs in step, check that every relative link and image path resolves, and keep the version literals (`0.2.12` / `versionCode 16`) consistent. No Gradle build is needed.
3. **Watch face or asset change:** edit `app/src/main/res/raw/watchface.xml` or the layout constants in `tools/gen_assets.py` (they must agree), run `python3 tools/gen_assets.py` when assets or previews change, then run `python3 tools/check_watchface.py` and confirm it ends with `OK … 3 styles, WFF v2 XSD`. Never hand-edit the generated PNGs under `docs/` or `app/src/main/res/drawable-nodpi/`.
4. Do not bump `versionName` / `versionCode` or push a `v*` tag unless the maintainer asked for a release; a `v*` tag (or **Actions → Release APK → Run workflow**) builds the signed APK and publishes the GitHub Release.
5. When the change alters something a wiki page summarises, mirror the change on the matching wiki page (`https://github.com/hanjoongcho/watchface-octocat/blob/main/docs/...`) in the same round.
6. Keep the documentation links in `README.md` and `README_ko.md` pointing at the repository `docs/` files — the wiki is the mirror, not the link target.
