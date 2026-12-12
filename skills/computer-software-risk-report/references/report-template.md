# Report template

The report is an inventory / audit list (`doc-general-guide` §0.1): data tables only, no commands, explanatory paragraphs, or side notes. One scope line and a metadata table open it; a link to the SOP copy closes it.

## Rules

- One language, the user's; the labels below are the Traditional Chinese default. In another language, translate every label once and use that set throughout.
- The first lines state the machine alias, the report version, and the collection date, so a single file sent on its own still shows which version it is.
- Every value comes from the snapshot and its `-risk.json`, and in a 追蹤更新 report also from the previous version's snapshot and `-risk.json`; section ⑤ also uses the file names and sizes in the snapshot folder. Write `—` for an empty cell.
- Follow the privacy rules in `SKILL.md`: machine alias only, paths as written in the snapshot, masked values kept as they are.
- Vulnerability ids are plain text, not links. Evidence wording, separators, and suggested versions follow `risk-rules.md`.

## File names

| File | Name |
| --- | --- |
| Markdown report | `<machine-alias>-inventory-<YYYY-MM-DD>-v<N>.md` |
| HTML report, when chosen | `<machine-alias>-inventory-<YYYY-MM-DD>-v<N>.html` |
| SOP copy | `regenerate-sop.md`, same folder as the report |

`<YYYY-MM-DD>` is the collection date of the snapshot. `<N>` starts at 1 and increases by one for each new version for the same machine alias; inside a run it equals the version of the `deliverables-guide` folder.

## Markdown skeleton

```markdown
# <machine-alias> 已安裝軟體資安清單 v<N>

範圍：<machine-alias> 上的作業系統與已安裝的 app、套件管理器項目、語言執行環境、全域套件、編輯器擴充、開機自動執行項目與系統延伸功能，收集於 <YYYY-MM-DD>。

| 項目 | 內容 |
| --- | --- |
| 機器代號 | <machine-alias> |
| 作業系統 | <作業系統> |
| 收集時間 | <collected_at> |
| 報告版本 | v<N> |
| 報告更新時間 | <YYYY-MM-DD HH:mm> |
| 報告類型 | 追蹤更新，比較 v<N-1>／全新報告 |
| 收集腳本 | <collector.name> <collector.version> |
| 資料來源 | 成功 <ok 數>，未安裝 <missing 數>，失敗 <error 數> |
| 線上查詢 | 已執行 <YYYY-MM-DD HH:mm>／使用者不同意／尚未執行 |
| 項目總數 | <③ 中目前已安裝的列數> |

## ① 風險摘要

| 風險等級 | 數量 |
| --- | --- |
| 高 | <n> |
| 中 | <n> |
| 低 | <n> |
| 無 | <n> |
| 執行檔位於使用者資料夾 | <n> |
| winget 新版未對應清單項目 | <n> |

## ② 需處理項目

| 名稱 | 類別 | 來源 | 目前版本 | 風險等級 | 依據 | 建議版本 |
| --- | --- | --- | --- | --- | --- | --- |

## ③ 完整清單

### 作業系統

| 名稱 | 版本 | 來源 | 安裝路徑 | 簽章 | 風險等級 |
| --- | --- | --- | --- | --- | --- |

### App

### 套件管理器

### 語言執行環境

### 全域套件

### 編輯器擴充

### 開機自動執行

### 系統延伸功能

## ④ 未能收集的來源與未執行的查詢

| 項目 | 狀態 | 原因 |
| --- | --- | --- |

## ⑤ 報告資料夾以外的檔案與下載資料

| 位置 | 路徑 | 大小 | 來源主機 | 狀態 |
| --- | --- | --- | --- | --- |

[重新產生報告](regenerate-sop.md)
```

## Rows and counts

- ③ holds one row per snapshot item, after the cask merge below, plus one 作業系統 row built from `platform`: 名稱 macOS or Windows, 版本 `platform.version`, 來源 `platform`, 安裝路徑 and 簽章 `—`.
- 項目總數 is the number of ③ rows for items installed now; 已移除 rows in a 追蹤更新 report are not counted. ① counts the same rows in its rows 高 to 執行檔位於使用者資料夾, which add up to 項目總數. The row winget 新版未對應清單項目 counts unmatched `winget` results, which are not ③ rows; list it only on Windows when there are such results.
- Metadata 作業系統: `<platform.os> <platform.version>，build <platform.build>，<platform.arch>`; when `platform.version` already starts with the product name, as on Windows, leave out `<platform.os>`.
- Metadata 報告更新時間: the last time version `<N>` was changed within its check; until then, the time the check ended (`SKILL.md` § Versions).
- Category headings in ③ map from `category`: `app` → App, `package-manager` → 套件管理器, `runtime` → 語言執行環境, `global-package` → 全域套件, `editor-extension` → 編輯器擴充, `autostart` → 開機自動執行, `system-extension` → 系統延伸功能. Leave out a heading with no rows.
- ② lists every row at 高, 中, 低, every 執行檔位於使用者資料夾 row, and every unmatched `winget` result. Its 類別 is the ③ heading label; an unmatched `winget` result has 類別 其他 and 風險等級 低, and ① counts it only in the row winget 新版未對應清單項目, not in 低.

### Comparison columns, 追蹤更新 only

A 全新報告 has no comparison columns. A 追蹤更新 report appends two columns at the end of the ② table and of every ③ table, in this order:

| Table | Columns |
| --- | --- |
| ② | 名稱 \| 類別 \| 來源 \| 目前版本 \| 風險等級 \| 依據 \| 建議版本 \| 上一版版本 \| 修復狀態 |
| ③ | 名稱 \| 版本 \| 來源 \| 安裝路徑 \| 簽章 \| 風險等級 \| 上一版版本 \| 修復狀態 |

Matching a ③ row with the previous version:

1. Item key: `source`, `name`, `id`, and for `pip` also `install_path`, since the same package can sit under several interpreters. Two exceptions:
   - `applications-dir`: when the app has an `id` (its bundle id, `CFBundleIdentifier`) in both versions, the key is `source` and `id` only, so an app renamed by its installer stays one item. Example: a cask upgrade that installs the same bundle id under a new app name.
   - A version or build inside `name` or `id` is removed before matching: every run of digit groups joined by `.`, then spaces left at either end. For example `examplepy-3.12.1-macos-aarch64` → `examplepy--macos-aarch64` and `Zulu 21.30.15` → `Zulu`. Homebrew formula and cask names and ids keep it, because `python@3.12` and `python@3.13` are separate packages.
   - The 作業系統 row matches on `platform`.
2. Row keys: a ③ row carries the key of its item; a merged cask-and-app row carries two, its app's and its cask's. A current row and a previous row match when they share a key, so a merged row in one version matches a standalone app row or a standalone cask row in the other, and a merged row matches a merged row on either key. A row may pair with one previous row per key. All rows paired this way count as one item for 修復狀態, and none of them is 新增 or 已移除.
3. Inside one key, pair equal versions first; then versions of the same release line, the same first two version segments, when each side has exactly one of that line; then, when exactly one unpaired version is left on each side, those two. Every other unpaired current version is 新增; every other unpaired previous version is 已移除.
4. 上一版版本 is the previous version of the item behind the shared key. When a merged row pairs on both keys, it shows the app's. It is `—` for 新增, and on an 已移除 row it is the version that item had in the previous version.

Levels for the comparison:

- Rate the previous item again with `risk-rules.md`, from the previous snapshot and `-risk.json`. When a row pairs with two previous rows, the previous level is the higher of the two. 執行檔位於使用者資料夾 counts as a level between 高 and 中.
- Compare like with like: use an online lookup's findings (OSV, endoflife.date, Homebrew, winget) on both sides only when that lookup has `lookups[].status` `ok` in both versions; otherwise leave it out on both sides. Offline findings always count. The 風險等級 column itself still shows the full current level.

| 修復狀態 | When |
| --- | --- |
| 新增 | No previous item paired |
| 已移除 | Previous item with no current item |
| 已修復 | Paired; the like-with-like previous level is 高, 執行檔位於使用者資料夾, 中, or 低, and the like-with-like current level is lower or 無 |
| 未修復 | Paired; the like-with-like current level is not 無 and not lower than the previous one |
| 未比對 | Paired; both like-with-like levels are 無, but the full level of either version is not 無, because it came from a lookup that ran in only one version |
| — | Paired; no level in either version |

Rows:

- An 已移除 item keeps one ③ row in the table of its previous category: 版本 `—`, 來源, 安裝路徑, and 簽章 from the previous snapshot, 風險等級 `—`, 上一版版本 the version it had in the previous version, 修復狀態 已移除.
- ② lists only rows that need action now, by the ② rule above; 已修復 rows appear there only while a lower level remains, and 已移除 rows never.
- For each lookup left out of the comparison, add a ④ row: 項目 `<lookup name> 上一版與本版比對`, 狀態 `未比對`, 原因 `本版未執行` or `上一版未執行`.
- Stage 2 fills the columns before stage 3 has run, so findings of lookups the previous version ran are left out until stage 4 fills the columns again.

### Homebrew cask and app

- A Homebrew cask and the app it installs in `/Applications` are one row in the App table when the cask token matches the app name ignoring case, spaces, hyphens, and the token suffixes `.us`, `-desktop`, and `-app`, for example cask `example-tool-app` and app `Example Tool`. A copy of the same app in `~/Applications` stays a row of its own. When the match is not clear, keep both rows.
- The merged row: 版本 is the app's version, because apps often update themselves; 來源 is `applications-dir + brew-cask <token>`. The cask row leaves the 套件管理器 table.
- The cask's newer version from `brew-outdated` counts only when it is newer than the app's version, by Version comparison in `risk-rules.md`.

### Sorting

| Section | Order |
| --- | --- |
| ② and each ③ table | Risk level, 高 first, 執行檔位於使用者資料夾 right after 高, 已移除 rows last; then name |
| ④ | 狀態 in the order 失敗, 部分未收集, 未安裝, 未執行, 未比對, 未檢查; then 項目 |
| ⑤ | 位置 in the order 快照資料夾, 專屬快取, tool locations; then 路徑 |

Names, 項目, and 路徑 sort ignoring case, then by Unicode code point, so Latin names come before Chinese and Japanese ones; equal names keep the snapshot order.

### Cell formats in ③

| Column | Format |
| --- | --- |
| 來源 | The `source` value; for pip packages add the interpreter, for example `pip · /usr/bin/python3` |
| 安裝路徑 | `install_path` as written, in backticks |
| 簽章 | `valid` → `有效（<signer>）`, except signer `ad-hoc` → 僅 ad-hoc 簽章; `invalid` → 無效; `unsigned` → 未簽章; `unknown` → 未知; `not-checked` → — |

## ④ 未能收集的來源與未執行的查詢

| Case | 項目 | 狀態 | 原因 |
| --- | --- | --- | --- |
| Source `missing` | source id | 未安裝 | `note`, or `此電腦未安裝` when empty |
| Source `error` | source id | 失敗 | `note` |
| Source `ok` whose note lists parts not collected | source id | 部分未收集 | `note` |
| Online lookup not run | `OSV 漏洞查詢`, `endoflife.date 停止支援查詢`, `Homebrew 新版查詢`, `winget 新版查詢` | 未執行 | `尚未詢問使用者`, or `使用者不同意線上查詢` |
| Online lookup failed | the lookup name | 失敗 | `lookups[].note` |
| A lookup that could not compare an item, for example a version that does not normalize | `<lookup name> <item name>` | 未檢查 | short reason |
| 追蹤更新: a lookup left out of the comparison | `<lookup name> 上一版與本版比對` | 未比對 | `本版未執行` or `上一版未執行` |
| Autostart item with signature `unknown` | item name | 未檢查 | `無執行檔路徑` when `install_path` is null, otherwise `執行檔不存在` |

List only the lookups that apply to the platform: `Homebrew 新版查詢` on macOS, `winget 新版查詢` on Windows.

The 原因 column is in the report's language: translate an English `note` into it, never copy it as it is; keep tool names, ids, and versions as written.

A note lists parts not collected when it contains one of these macOS phrases: `missing:`, `failed:`, `inside a user folder, not run:`, `without pip or failed:`, `virtual environments or user folders skipped:`, `unreadable files:`; on Windows, a note that names parts the collector could not read. A note that only counts what was read, such as `interpreters listed: 3`, does not; nor, on Windows, does a note that only counts interpreters skipped by design: Microsoft Store aliases, virtual environments, user folders, and network paths.

## ⑤ 報告資料夾以外的檔案與下載資料

Everything the skill wrote outside the report folder, and everything downloaded wherever it went. Data only; the rows come from `-risk.json` `files`, one row per entry, and from the snapshot folder.

| Case | 位置 | 路徑 | 大小 | 來源主機 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| Inside a run: the snapshot and `-risk.json` | 快照資料夾 | file name | size | — | 保留 |
| A cache folder, one `files` entry | 專屬快取 | the folder from the run folder or the report folder, starting `cache/` and ending `/` | total size, then `，<file_count> 個檔案` | `host`, or `本機產生` when `host` is null | 已刪除 after stage 4, otherwise 保留 |
| A changed subfolder of a tool's own location, one `files` entry, for example in winget's data folder | the tool, for example `winget 資料夾` or `Homebrew 預設快取` | the subfolder with the home folder as `~`, ending `/` | total size of the added or changed files, then `，<file_count> 個檔案` | `host`, or `本機產生` when `host` is null | 保留 |
| Nothing written outside the report folder and nothing downloaded | — | `無` | — | — | — |

- One row per file for the snapshot folder; one row per cache folder, and one row per changed subfolder of a tool's own location, never one per file. Which folders form a row, and the host of each, is set in `risk-rules.md` under `files`: every file under `cache/homebrew/api/` has the Homebrew host, and the other Homebrew folders are 本機產生.
- 大小 uses decimal units, 1 KB = 1,000 bytes and 1 MB = 1,000,000 bytes: under 1,000 bytes `<1 KB`; under 1 MB in KB rounded to a whole number; otherwise MB with one decimal. For example 640 bytes → `<1 KB`, 45,300 bytes → `45 KB`, 3,210,000 bytes → `3.2 MB`. In the `.html`, write `<1 KB` as `&lt;1 KB`.
- Paths never show the run's own location: dedicated cache paths start at `cache/`.

## HTML

Write the `.html` only when the user chose it. Same sections, tables, columns, and wording as the `.md`, including the comparison columns in a 追蹤更新 report.

- One file: `<!DOCTYPE html>`, `<meta charset="utf-8">`, the CSS inside one `<style>` element.
- No external resources: no `http://` or `https://` anywhere, no web fonts, no images from elsewhere, no scripts.
- Escape `&`, `<`, `>` in every value, including masked values such as `~/<user-content>/…` and `<uid>`.
- The only link is the relative link to `regenerate-sop.md`.

```html
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<title><machine-alias> 已安裝軟體資安清單 v<N></title>
<style>
body { font-family: -apple-system, "Segoe UI", "PingFang TC", "Microsoft JhengHei", sans-serif; margin: 2rem; color: #1f2328; }
table { border-collapse: collapse; margin: 0.5rem 0 1.5rem; }
th, td { border: 1px solid #d0d7de; padding: 0.3rem 0.6rem; text-align: left; vertical-align: top; }
th { background: #f6f8fa; }
code { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.9em; }
@media print { body { margin: 0; } }
</style>
</head>
<body>
<h1><machine-alias> 已安裝軟體資安清單 v<N></h1>
<p>範圍：…</p>
<!-- metadata table, then sections ① to ⑤ as in the Markdown skeleton -->
<p><a href="regenerate-sop.md">重新產生報告</a></p>
</body>
</html>
```
