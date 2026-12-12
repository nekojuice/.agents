# Risk rules and online lookups

How each item gets a risk level, how versions are compared, what stage 3 asks before using the network, which hosts it contacts, where downloaded data goes, and the format of `<snapshot base name>-risk.json`.

## Risk levels

Give each item the highest level that applies.

| Level | Applies when |
| --- | --- |
| 高 High | A known vulnerability affects the installed version and a fixed version exists; or an autostart item's executable has unknown origin: signature `unsigned`, `invalid`, or signer `ad-hoc`, and the path is not under a package manager prefix (`/opt/homebrew`, `/usr/local/Cellar`, `/usr/local/Caskroom`, `scoop`, `chocolatey`) or an operating-system folder (`/System`, `/usr/bin`, `/usr/libexec`, `/bin`, `/sbin`, `%SystemRoot%\System32`, `%SystemRoot%\SysWOW64`, `%SystemRoot%\WinSxS`; files directly in `%SystemRoot%` are not covered) |
| 中 Medium | The release has reached end of life; or an app or autostart executable is `unsigned`, `invalid`, or signed `ad-hoc` only; or a known vulnerability affects the installed version but no fixed version exists yet |
| 低 Low | A newer version is known and no known vulnerability affects the installed version |
| 無 None | None of the above |

- Autostart items whose executable is in a protected user location (`install_path` `~/<user-content>/…`, signature `not-checked`) get no level: the risk column reads 「執行檔位於使用者資料夾」, the item is listed in section ②, and section ① counts it in its own row.
- Autostart items with no executable or a missing executable (signature `unknown`) get level 無 and are listed in section ④ as not checked.
- The operating system is judged as one more item, the `platform` row: end of life and newer version from endoflife.date.
- In a 追蹤更新 report the previous version's items are rated again with these rules, from the previous snapshot and `-risk.json`, for the 修復狀態 column; `report-template.md` says which lookups count on both sides.

## Version comparison

"Newer" always means strictly greater than the installed version after these steps; an equal or lower version means no update, even when a source reports it.

1. Normalize both versions:
   - Homebrew revision suffix `_<digits>`: when both versions come from Homebrew (snapshot and `brew outdated`), keep it as one more numeric segment, so `78.3_1` is newer than `78.3`; a revision is often a rebuild against a patched dependency. Remove it everywhere else, for example to match an endoflife.date cycle.
   - Homebrew cask versions: keep the part before the first `,`; for `zulu`, `zulu@<n>`, also keep the Zulu build after the `,`, for the azul-zulu rule below.
   - Remove a leading `v`; keep the first token, so `7.0.6 (84834)` → `7.0.6`.
2. Split on `.`, `-`, `+`, and `_`. Compare segments left to right: two numbers as numbers, two texts as text ignoring case, and a number is greater than a text, so `1.0` is newer than `1.0-beta`. A missing segment counts as the number 0.
   - A segment that starts with a digit and also holds letters, such as `2f1` or `3c`, is split again where digits and letters meet (`2f1` → `2`, `f`, `1`) and its pieces are compared the same way, so `10f1` is newer than `2f1`. When either side's segment is split this way and one side runs out of pieces first, that side is older, so `1.2.3c` is newer than `1.2.3`; this replaces the missing-segment rule inside the segment. Exception: when the first letter piece is a pre-release marker (`a`, `b`, `c` followed by a digit, `rc`, `alpha`, `beta`, `pre`, `dev`), the side that has it is older, so `1.2.0rc1` is older than `1.2.0` and `1.0b2` older than `1.0`.
3. When a version does not start with a digit after step 1, count it as newer only when the source itself lists the item as outdated (`brew outdated`, winget) and the strings differ.

## Evidence and suggested version

The report's 依據 column names the evidence, never a sentence of explanation. Several kinds of evidence go in this order, joined by `；`: vulnerability, end of life, signature, unknown-origin autostart, newer version.

| Evidence | Written as |
| --- | --- |
| Vulnerability | One id per vulnerability after merging duplicates: OSV records that share a `CVE-` alias, or list each other's ids in `aliases`, are one vulnerability. Show its `CVE-` id, otherwise the OSV id; join with `、`; after 5 ids add `等 <total> 項`, counted after merging |
| End of life | `EOL <YYYY-MM-DD>` |
| Signature | `未簽章`, `簽章無效`, `僅 ad-hoc 簽章` |
| Unknown origin autostart | `來源不明且開機自動執行` |
| Newer version, item was looked up in OSV with no finding | `有新版` |
| Newer version, item was not looked up in OSV: no ecosystem, stage 3 declined or not yet run | `有新版；未查詢漏洞` |

建議版本 is the highest of the versions that apply, shown normalized: a cask version without the part after the `,`, except the Zulu build of `zulu` casks.

| Evidence | Suggested version | Field in `-risk.json` |
| --- | --- | --- |
| Vulnerability with a fix | For each vulnerability, the lowest fixed version above the installed version; across vulnerabilities, the highest of those | `vulnerabilities[].fixed_version` |
| End of life | `latest` of the oldest release cycle of the same product that is not end of life | `supported_version` |
| Newer version | The newer version | `available_version` |

Write `—` when none applies.

## Offline judgments, stage 2

Use only the snapshot.

| Signal | Field | Level it can give |
| --- | --- | --- |
| Signature | `signature.status`, `signature.signer` | 高 for unknown-origin autostart, 中 for apps and other autostart |
| Newer version known locally | `latest_known`, when the snapshot has it; on macOS it is always null, so Homebrew newer versions come from stage 3 | 低 |
| Executable in a user folder | `install_path` `~/<user-content>/…` on `autostart` | 「執行檔位於使用者資料夾」 |

Vulnerability, end-of-life, and Homebrew newer-version findings need stage 3.

On Windows the signature status comes from `Get-AuthenticodeSignature`, which may check certificate revocation over the network; stage 1 on Windows is offline only on a best-effort basis.

## Online lookups at a glance

`<cache>` is the dedicated cache: the run's `cache/` inside a factory, manager, or helper run, otherwise `cache/` inside the report folder. Sizes are estimates; state them in the prompt as estimates. Sizes are decimal everywhere in this skill: 1 KB = 1,000 bytes, 1 MB = 1,000,000 bytes.

| Lookup | Platform | Hosts | Sends | Writes | Estimated size |
| --- | --- | --- | --- | --- | --- |
| OSV | both | `api.osv.dev` | Package name, version, ecosystem | `<cache>/osv/` | under 1 MB |
| endoflife.date | both | `endoflife.date` | Product name only; release cycles are matched locally | `<cache>/endoflife/` | under 1 MB |
| Homebrew | macOS | `formulae.brew.sh`, or the host in `HOMEBREW_API_DOMAIN` when the user set one | Nothing about the installed packages; it downloads the whole public index | `<cache>/homebrew/` | about 17 MB downloaded, about 41 MB written: the index, files Homebrew derives from it, and a local cache of compiled Ruby code (bootsnap, about 7 MB) |
| winget | Windows | `cdn.winget.microsoft.com` (the `winget` source only) | Nothing about the installed programs; it refreshes its source index, an `.msix` package that holds index data, not a program | winget's own data folder, which cannot be redirected: `%LOCALAPPDATA%\Packages\Microsoft.DesktopAppInstaller_8wekyb3d8bbwe\`; it may also write outside it (system package registration, temporary files), which this skill cannot check | about 4.2 MB, also when the lookup fails after the download |

Requests carry the tool's User-Agent: Homebrew sends `Homebrew/<version> (Macintosh; <arch> Mac OS X <version>) curl/<version>`; `curl` sends `curl/<version>`; Windows PowerShell sends its own and the Windows version. The consent prompt names these kinds of information, not their values, with one wording per platform, written without a platform label:

| Platform | `<User-Agent 內容>` |
| --- | --- |
| macOS | Homebrew 版本、macOS 版本與 CPU 架構，以及 curl 版本 |
| Windows | PowerShell 與 Windows 版本 |

Filling it needs no command; do not run `brew --version` or any other tool before consent for it.

## Stage 3 consent prompt

Ask every time stage 3 runs, in the user's language, and wait for the answer. Fill every `<…>` from the snapshot and the table above. In the prompt shown to the user, write `<cache>` and `<risk-file>` as exact absolute paths; wherever the prompt is recorded (report, notes, logs, results handed to an orchestrator), write their home folder part as `~`. Count Homebrew formulae as distinct formula names; when the number of installed versions differs, add it, for example `formula 30 個（已安裝版本 32 個）`. Leave out a numbered entry whose lookup has nothing to do, and the entry for the other platform. Traditional Chinese by default:

```text
下一步「查詢風險」需要連網。以下逐項列出連線主機、送出內容、本機寫入位置與預估大小，請回覆「同意」或「不同意」。

1. OSV 漏洞查詢
   - 連線主機：api.osv.dev
   - 送出：套件名稱、版本、生態系，共 <總項目數> 項：<每個生態系的項目數，例如 npm 3 項、PyPI 12 項>
   - 寫入：<cache>/osv/，預估 1 MB 以下
2. endoflife.date 停止支援查詢
   - 連線主機：endoflife.date
   - 送出：產品名稱 <產品數> 個：<產品名稱，例如 nodejs、python、macos>；版本週期只在本機比對，涵蓋 <項目數> 項
   - 寫入：<cache>/endoflife/，預估 1 MB 以下
3. Homebrew 新版查詢
   - 連線主機：<Homebrew 主機>
   - 動作：下載 Homebrew 的公開套件索引，再以 brew outdated 比對已安裝的 formula <數量> 個、cask <數量> 個；不送出已安裝清單；不更新 Homebrew 本身，不安裝或升級任何套件
   - 寫入：<cache>/homebrew/，預估下載約 17 MB、寫入約 41 MB，其中約 7 MB 是 Homebrew 在本機產生的 Ruby 編譯快取
4. winget 新版查詢
   - 連線主機：<winget 主機>
   - 動作：執行 winget upgrade --source winget --disable-interactivity，比對已安裝程式 <數量> 項；winget 會更新它自己的來源索引（索引資料，不是程式）
   - 寫入：winget 自己的資料夾，無法改放專屬快取：<實際路徑>，預估約 4.2 MB；查詢失敗時也可能已經寫入；winget 也可能寫到該資料夾以外（系統套件登錄、暫存檔），本 skill 無法檢查；查詢後保留，不由本 skill 刪除

查詢結果另寫入 <risk-file>，預估 1 MB 以下，保留。
連線時會附上工具的 User-Agent：<User-Agent 內容>。
不會送出：檔案路徑、使用者名稱、主機名稱、機器代號、簽章資訊、從本機資料夾連結的套件。
只連線到上列主機，只下載資料，不下載任何可執行檔；工具在專屬快取內自行產生的快取也算在寫入量內。專屬快取 <cache> 在報告更新後刪除；報告「⑤ 報告資料夾以外的檔案與下載資料」逐一列出每個資料夾的檔案數、大小與來源主機。
不同意時不連網，只做離線判斷，並在報告「④ 未能收集的來源與未執行的查詢」註明。
```

`<risk-file>` is `<snapshot folder>/<snapshot base name>-risk.json`.

When the user agrees, record the answer in `-risk.json` `consent`. When the user declines, write no `-risk.json`, create no cache, and record it in section ④.

## OSV

Items with a non-null `ecosystem`. Deduplicate by ecosystem, name, and version. Send at most 1000 queries per request. Homebrew formulae and casks, apps, editor extensions, and autostart items have no OSV ecosystem and are not looked up.

Request body:

```text
{"queries": [{"package": {"name": "<name>", "ecosystem": "<ecosystem>"}, "version": "<version>"}]}
```

macOS, body on stdin, one file per request:

```bash
curl -sS --proto '=https' --max-time 60 -H 'Content-Type: application/json' --data-binary @- -o <cache>/osv/querybatch-<n>.json https://api.osv.dev/v1/querybatch
```

```bash
curl -sS --proto '=https' --max-time 60 -o <cache>/osv/vulns/<id>.json https://api.osv.dev/v1/vulns/<id>
```

Windows:

```powershell
Invoke-RestMethod -Method Post -Uri https://api.osv.dev/v1/querybatch -ContentType 'application/json' -Body $body -MaximumRedirection 0 -TimeoutSec 60 -OutFile <cache>\osv\querybatch-<n>.json
```

- Response: `results[i].vulns[]` holds `id` for query `i`, in the same order; an empty object means no known vulnerability. When a result carries `next_page_token`, repeat that query with `"page_token"` set.
- For each vulnerability id, read `GET https://api.osv.dev/v1/vulns/<id>`:
  - `aliases` gives the CVE ids.
  - Use only `affected[]` entries whose `package.name` and `package.ecosystem` match the item, and in them only `ranges[]` of type `ECOSYSTEM` or `SEMVER`. A `GIT` range's `fixed` is a commit, never a version.
  - The fixed version for this vulnerability is the lowest `events[].fixed` above the installed version in those ranges; none means no fix yet.
- A response that is not JSON is discarded and recorded as an error.

## endoflife.date

Runtimes, JDKs, and the operating system. Only the product name is sent; normalize versions as in Version comparison and match the release cycle locally.

| Item | Product | Cycle |
| --- | --- | --- |
| `node`: path-command, version-manager; Homebrew `node`, `node@<n>` | `nodejs` | major |
| `python3`, `cpython`, version-manager `python`; Windows path-command `python` and `py-launcher`; Homebrew `python@<x.y>` | `python` | major.minor |
| `ruby`: path-command, version-manager; Homebrew `ruby`, `ruby@<x.y>` | `ruby` | major.minor |
| `go`; Homebrew `go` | `go` | major.minor |
| `php`; Homebrew `php`, `php@<x.y>` | `php` | major.minor |
| `.NET SDK`, `Microsoft.NETCore.App`, `Microsoft.AspNetCore.App`, `Microsoft.WindowsDesktop.App` | `dotnet` | major |
| `java-home` vendor Azul; Homebrew cask `zulu`, `zulu@<n>` | `azul-zulu` | major |
| `java-home` vendor Eclipse Adoptium; Homebrew cask `temurin`, `temurin@<n>` | `eclipse-temurin` | major |
| `java-home` vendor Amazon; Homebrew cask `corretto`, `corretto@<n>` | `amazon-corretto` | major |
| `java-home` vendor Microsoft | `microsoft-build-of-openjdk` | major |
| `java-home` vendor Oracle | `oracle-jdk` | major |
| `platform` macOS | `macos` | major |
| `platform` Windows | `windows` | release whose name matches the edition and feature update of `platform.build` |

Items not in this table are not looked up. A Windows path-command `java` has no vendor in the snapshot, so it is not looked up; section ④ lists it as 未檢查 with the reason 無法判定 JDK 廠商.

Request, one per product:

```bash
curl -sS --proto '=https' --max-time 60 -o <cache>/endoflife/<product>.json https://endoflife.date/api/v1/products/<product>
```

```powershell
Invoke-RestMethod -Uri https://endoflife.date/api/v1/products/<product> -MaximumRedirection 0 -TimeoutSec 60 -OutFile <cache>\endoflife\<product>.json
```

- Read `result.releases[]`: `name` is the cycle, `isEol` and `eolFrom` give end of life, `latest.name` the newest version in that cycle. A supported cycle may have `eolFrom` null.
- `supported_version`: `latest.name` of the oldest release whose `isEol` is false. For `windows`, only among releases of the same major version and the same servicing line as the installed one (general releases or LTSC).
- A `platform.build` that matches no release, such as a preview build, gets no result; section ④ lists it as 未檢查 with the reason 版本對不到停止支援週期.
- `azul-zulu`: `latest.name` is a Zulu build number, not a JDK version. Compare it with the Zulu build: the number in the `java-home` item name, for example `Zulu 21.30.15`, or the cask version after the `,`.
- When the v1 endpoint fails, use `GET https://endoflife.date/api/<product>.json`, same host and folder: fields `cycle`, `eol` as a date or boolean, `latest`.
- Write a result for every item looked up, including supported cycles, so the end-of-life date is kept.

## Homebrew, macOS

Only after consent. The stage 1 snapshot has no Homebrew newer versions; this lookup supplies them. `HOMEBREW_CACHE` points Homebrew's package index at the dedicated cache (`<cache>/homebrew/api/`), and `HOMEBREW_TEMP` its temporary files. Both folders must exist and be writable first: otherwise Homebrew silently falls back to its default locations.

1. Create the folders:

```bash
mkdir -p <cache>/homebrew/tmp
```

2. List the default Homebrew cache before the lookup; keep the output for step 4:

```bash
find "$(env -u HOMEBREW_CACHE brew --cache)" -exec stat -f '%m %z %N' {} + | sort | shasum
```

3. Run the lookup:

```bash
HOMEBREW_CACHE=<cache>/homebrew HOMEBREW_TEMP=<cache>/homebrew/tmp HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_FORCE_API_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_ENV_HINTS=1 brew outdated --json=v2 </dev/null
```

4. Run the step 2 command again. A different result means Homebrew wrote outside the dedicated cache: stop, tell the user which files changed, and record them in `-risk.json` `files` with location `tool-default`, one entry per changed subfolder as set under `files` below.

- `HOMEBREW_FORCE_API_AUTO_UPDATE` downloads the package index; `HOMEBREW_NO_AUTO_UPDATE` keeps Homebrew itself from updating. Nothing is installed or upgraded.
- Keep steps 2 and 4 on every run: a Homebrew version may write outside `HOMEBREW_CACHE` and `HOMEBREW_TEMP`.
- What the command writes: `<cache>/homebrew/api/` holds the downloaded index and files Homebrew derives from it; `<cache>/homebrew/bootsnap/` and `<cache>/homebrew/tool-selection/` are generated on this computer. Record them as in `files` below.
- `brew --cache` in step 2 only prints a path: Homebrew's `brew.sh` answers it before any update or download, so it may also be read before consent, for example to fill the SOP's `<brew-cache>`. It needs no line in the consent prompt.
- Which host Homebrew contacted cannot be fully proven by sampling open connections, for example with `lsof`: the download can finish between samples, so such a check is best effort. The file ending in `.etag.url` in `<cache>/homebrew/api/` holds the URL the index came from; read its host before stage 4 deletes the cache.
- Read `formulae[]` and `casks[]`: `name`, `installed_versions[]`, `current_version`. Write one result per installed version that matches a snapshot item, `query_source` `brew-outdated`, `available_version` `current_version`. Apply Version comparison before using it.
- A cask that updates itself may be missing from the output; its app row has no Homebrew newer version.

## winget, Windows

Only after consent. It refreshes winget's source index in winget's own data folder, which this skill cannot redirect. Query the `winget` source only: it needs no Microsoft Store source agreement and does not contact the Store host. Do not add `--accept-source-agreements`; when winget still stops on a source agreement, record the error, record what it wrote anyway (step 3), and tell the user they can accept it themselves.

1. List winget's data folder before the lookup:

```powershell
Get-ChildItem -Recurse -File "$env:LOCALAPPDATA\Packages\Microsoft.DesktopAppInstaller_8wekyb3d8bbwe" | Select-Object FullName, Length, LastWriteTime
```

2. Run the lookup:

```powershell
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
winget upgrade --source winget --disable-interactivity
```

3. Run the step 1 command again and record the added or changed files in `-risk.json` `files` with location `tool-default`, one entry per changed subfolder as set under `files` below; they are kept.

- Parse the table by column positions, not by header text: the header may be in the system language. Take each column's start from the header line above the dashed separator, and measure positions in display width, counting East Asian wide characters as 2. The columns are, in order, name, id, version, available, source.
- A winget row whose name equals a `registry-uninstall` item's name, ignoring case, is that item; its available version becomes the newer version. When the name matches several items, the result applies to each of them.
- A name that winget cut short ends in `…`: match it to the one item whose name starts with the part before `…`, ignoring case. When none or several items match, match the row's id to an item id instead; when that matches nothing either, the row is unmatched.
- The installed version is always the snapshot's; winget's version column is not used. The available version counts only when newer by Version comparison.
- A row that matches no item becomes a result with `item.source` `winget`; it is shown in section ② under category 其他 and counted in its own row of ① (`report-template.md`).

## `-risk.json` format

Written next to the snapshot as `<snapshot base name>-risk.json`, UTF-8 without BOM. The snapshot itself is never changed.

```json
{
  "schema_version": "1",
  "snapshot": "<snapshot file name>",
  "consent": { "answer": "yes", "answered_at": "YYYY-MM-DDTHH:mm:ss±HH:MM", "relayed_by": null },
  "lookups": [
    { "query_source": "osv | endoflife | brew-outdated | winget", "status": "ok | error", "queried_at": "YYYY-MM-DDTHH:mm:ss±HH:MM", "note": "" }
  ],
  "files": [
    { "location": "dedicated-cache | tool-default", "path": "<folder>/", "file_count": 0, "size": 0, "host": "<host, or null when generated locally>", "query_source": "osv | endoflife | brew-outdated | winget", "deleted": false }
  ],
  "results": [
    {
      "item": { "source": "pip", "name": "<name>", "version": "<installed version>", "install_path": "<as in the snapshot, or null>" },
      "query_source": "osv | endoflife | brew-outdated | winget",
      "vulnerabilities": [
        { "id": "<OSV id>", "aliases": ["<CVE id>"], "fixed_version": "<version or null>" }
      ],
      "fix_available": null,
      "eol_date": null,
      "is_eol": null,
      "supported_version": null,
      "available_version": null,
      "queried_at": "YYYY-MM-DDTHH:mm:ss±HH:MM"
    }
  ]
}
```

| Field | Rule |
| --- | --- |
| `consent.answered_at` | When the user answered, to the second; when only the minute is known, seconds `00` |
| `consent.relayed_by` | `null` when the user answered you directly; otherwise the role that relayed the answer, for example `orchestrator` |
| `files` | `host` holds one host; when one folder was filled from several hosts, join them with `, ` (section ⑤ joins them with 、). One entry per folder, never per file, for everything stage 3 wrote apart from `-risk.json` itself; the groups are in the table below. `path` ends in `/`; it is relative to the dedicated cache for `dedicated-cache`, and the full path with the home folder as `~` for `tool-default`. `file_count` counts files in the folder and all its subfolders, for `tool-default` only the files the lookup added or changed; `size` is their total in bytes. Leave out a folder with no such files. Stage 4 sets `deleted` to `true` after deleting the dedicated cache |
| `item` | `source`, `name`, `version`, `install_path` exactly as in the snapshot, so each result maps back to one item. The operating system uses `source` `platform`, `name` the `platform.os` value, `version` `platform.version`, `install_path` null |
| `vulnerabilities` | One object per OSV record, with its CVE aliases and its fixed version above the installed version; `[]` when OSV found none; `null` in results that are not `osv`. Duplicates are merged only when the report is written; when merged records give the same fixed version in different spellings (`2.1`, `2.1.0`), show the spelling with more segments, for example `2.1.0` rather than `2.1` |
| `fix_available` | `true` when any vulnerability has a fixed version, `false` when none has, `null` when not an `osv` result |
| `eol_date`, `is_eol`, `supported_version` | From endoflife.date; `null` otherwise |
| `available_version` | Newer version from `brew-outdated`, `winget`, or endoflife.date `latest` of the same cycle, only when newer by Version comparison; `null` otherwise |
| `lookups[].note` | In the report's language |
| `lookups[].status` | `error` with a short `note`, such as `timeout` or `HTTP 503`, when a service failed; list it in section ④. A 追蹤更新 report uses a lookup in the comparison only when it is `ok` in both versions' `-risk.json`; a version without `-risk.json` ran no lookup |

`files` groups:

| Folder | `host` | `query_source` |
| --- | --- | --- |
| `osv/` | `api.osv.dev` | `osv` |
| `endoflife/` | `endoflife.date` | `endoflife` |
| `homebrew/api/`, every file in it, including those Homebrew derives from the index | the Homebrew host from the consent prompt | `brew-outdated` |
| Every other folder directly under `homebrew/`, for example `bootsnap/` and `tool-selection/` | `null`, generated locally | `brew-outdated` |
| Files directly in `homebrew/`, if any: one entry `homebrew/` that counts only those files | `null`, generated locally | `brew-outdated` |
| `tool-default`, a tool's own location such as Homebrew's default cache or winget's data folder: one entry per changed subfolder, that is each folder directly under the location that holds an added or changed file at any depth; added or changed files directly in the location form one more entry for the location itself | Homebrew's default cache: `api/` the Homebrew host, every other entry `null`, as in the dedicated cache; winget: `AC/` (the downloaded index) the winget host, `LocalState/` (logs) and `Settings/` `null`, generated locally | `brew-outdated`, `winget` |

OSV items with no vulnerability need no result row; endoflife.date writes a row for every item looked up. Every timestamp has the local offset.
