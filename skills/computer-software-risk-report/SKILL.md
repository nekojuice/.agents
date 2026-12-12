---
name: computer-software-risk-report
description: >-
  Inventories the development tools, language runtimes, global packages,
  editor extensions, apps, and autostart items installed on a macOS or Windows
  computer, and turns them into a versioned security inventory report: collect
  an offline snapshot with the bundled script, write the report, look up known
  vulnerabilities, end-of-life dates, and newer versions only after the user
  agrees, update the report, and track changes in new versions on later runs.
  Use when the user asks to audit, inventory, or re-check the software
  installed on their Mac or Windows PC for security risk. Not for Linux, for
  scanning user documents, project folders, or virtual environments, or for
  live incident response.
disable-model-invocation: true
metadata:
  author: Claude Code Opus 5.5
  version: "1.1"
  last_updated: "2026-12-12T10:39:07"
extends: doc-general-guide
---

# computer-software-risk-report

Inventory what is installed on one computer, judge its risk, and keep a versioned report.

| Stage | Reads | Writes | Network |
| --- | --- | --- | --- |
| 1 Collect | The computer, through the bundled script | Snapshot | None |
| 2 Write the report | Snapshot | Report version `<N>` | None |
| 3 Look up risk | Snapshot | `-risk.json`; downloaded data in the dedicated cache | Only after the user agrees, every time, only to the hosts named in the consent prompt |
| 4 Update the report | Snapshot, `-risk.json`, the dedicated cache | Report version `<N>`, in place; then deletes the dedicated cache | None |
| 5 Later runs | The computer, through the bundled script; the previous version's report, and for 追蹤更新 its snapshot and `-risk.json` | Version `<N+1>`: new snapshot, report, SOP copy | As stage 3 |

## Files

| File | Use |
| --- | --- |
| `scripts/collect-macos.zsh` | Stage 1 collector for macOS |
| `scripts/collect-windows.ps1` | Stage 1 collector for Windows, Windows PowerShell 5.1 |
| `references/snapshot-schema.md` | Snapshot JSON schema v1 and field notes |
| `references/report-template.md` | Report sections, tables, comparison columns for 追蹤更新, sorting, md and html rules |
| `references/risk-rules.md` | Risk levels, version comparison, the stage 3 consent prompt, online lookups with their hosts, cache paths, and sizes, `-risk.json` format |
| `references/regenerate-sop.md` | Operator SOP, Traditional Chinese; a copy goes with every report |

## Before stage 1

Settle these with the user once per run; do not ask again for what the user already said.

1. **Platform**: detect it (`uname -s` → `Darwin` is macOS; on Windows use PowerShell). Linux is out of scope: say so and stop.
2. **Output location**, in this order:
   - Inside a factory, manager, or helper run: follow `deliverables-guide`. The report goes in a version folder under the run's `deliverables/`, named `<YYYY-MM-DD>_<topic>_v<N>`. The topic is `computer-software-risk-report`, or `<machine-alias>-computer-software-risk-report` when the run covers several machines, unless the user or the orchestrator's contract names another topic. Update `deliverables/README.md`. Snapshots and `-risk.json` go in the run's `_snapshots/`, never in `deliverables/`. The dedicated cache is the run's `cache/`.
   - Otherwise: the folder the user gave. Snapshots and `-risk.json` sit in the same folder as the report; the dedicated cache is `cache/` inside that folder.
   - Neither: ask the user for the output folder. Never pick one yourself.
3. **Machine alias**: use the one the user gives; otherwise `mac-01` or `win-01`. Never use the host name or account name.
4. **Report format**: `.md` by default; add a single offline `.html` when the user asks for it.
5. **Report language**: the language the user is using with you, one language throughout; template labels default to Traditional Chinese.

File names, with `<date>` the collection date and `<N>` the report version:

| File | Name |
| --- | --- |
| Snapshot | `<machine-alias>-inventory-<date>-v<N>.json` |
| Online lookup results | `<machine-alias>-inventory-<date>-v<N>-risk.json` |
| Report | `<machine-alias>-inventory-<date>-v<N>.md`, optional `.html` with the same base name |
| SOP copy | `regenerate-sop.md`, in the same folder as the report |

## Downloads and writes

These rules bind you and any worker following this skill. They hold in every stage.

- **Dedicated cache.** Everything a stage downloads goes into the dedicated cache, one subfolder per tool: `cache/homebrew/`, `cache/osv/`, `cache/endoflife/`. Create the subfolders before the lookup that uses them.
- **Hosts.** Connect only to the hosts named in the consent prompt the user agreed to, over HTTPS, without following redirects to other hosts. Checking afterward which hosts a tool contacted is best effort: sampling open connections, for example with `lsof`, can miss a short download (`references/risk-rules.md`).
- **Data only.** Download only data: JSON responses and package indexes. Never download an installer, a script, or a binary. A tool may build local caches of its own inside the dedicated cache, for example Homebrew's bootsnap cache of compiled Ruby code; they are generated on this computer, not downloaded, are deleted with the dedicated cache after stage 4, and are listed in ⑤ as 本機產生.
- **Where to write.** Write only into the output folder, the snapshot folder, and the locations the consent prompt names. When a tool cannot be pointed at the dedicated cache, for example winget's own source data on Windows, name its real location in the consent prompt. If you find that a tool would write anywhere else, or did, stop and ask the user before going on.
- **Record.** Section ⑤ of the report lists what the skill wrote outside the report folder: the snapshot and `-risk.json` one row each when they sit elsewhere, one row per cache folder, and one row per changed subfolder of a tool's own location, never one per file, with file count, total size, and source host or 本機產生. The folder rows come from `-risk.json` `files` (`references/report-template.md`, `references/risk-rules.md`).
- **Delete.** After stage 4 has updated the report, delete the dedicated cache and record it as deleted in ⑤. Files a tool kept in its own location stay, and ⑤ says so.

## Privacy rules

These rules bind the scripts and you.

- Read only the snapshot and its `-risk.json`, the dedicated cache, the previous version's report for its machine alias and version number, in a 追蹤更新 run the previous version's snapshot and `-risk.json`, and this skill's files. Do not open AI tool settings (for example MCP settings), shell history, documents, desktop, downloads, source code folders, or cloud-drive folders, and do not run extra inventory commands of your own; if something is missing, record it in section ④.
- Autostart items carry only a name and an executable path, without arguments. App last-used times are never collected.
- Home paths are written as `~` in everything recorded: the report, the snapshot, `-risk.json`, logs, notes, and results handed to an orchestrator. The one exception is the stage 3 consent prompt as shown to the user, which gives the absolute path so the user sees exactly where files go; when that prompt is recorded anywhere, its home folder part is written as `~` too.
- Inside the home folder only these install locations are shown; every other home location, and anything under them that resolves elsewhere in the home folder, is written as `~/<user-content>/…` and is not opened:
  - macOS: `~/Library` except `~/Library/Mobile Documents` and `~/Library/CloudStorage`; `~/Applications`, `~/.local`, `~/.cargo`, `~/.rustup`, `~/.bun`, `~/.nvm`, `~/.volta`, `~/.fnm`, `~/.pyenv`, `~/.rbenv`, `~/.asdf`, `~/.sdkman`, `~/.dotnet`, `~/go/bin`, `~/.vscode`, `~/.cursor`, `~/.windsurf`.
  - Windows: `%LOCALAPPDATA%` and `%APPDATA%` except OneDrive paths; under `%USERPROFILE%`: `.cargo`, `.rustup`, `.bun`, `.dotnet`, `.local`, `go\bin`, `.pyenv`, `scoop`, `.vscode`, `.cursor`. The Documents, Desktop, Downloads, Pictures, Videos, and Music known folders, including redirected ones, and `$env:OneDrive`, `$env:OneDriveCommercial`, `$env:OneDriveConsumer` are always protected, even inside an allowed folder.
- An autostart executable in a protected location keeps its row, with path `~/<user-content>/…` and signature `not-checked`.
- A global package that is linked or installed from a local folder (npm link, pnpm link, `cargo install --path`) keeps its real name only when its folder is a usual install location: the home allowlist, the Homebrew prefix, or a system folder (macOS `/usr`, `/usr/local`, `/opt/local`, `/Library`, `/Applications`, `/System`; Windows Program Files, ProgramData, `%SystemRoot%`). Anywhere else, inside or outside the home folder, it is named `<linked-local-package>` with `id`, `ecosystem`, and `install_path` null, and it is never sent online.
- Signers are written as the certificate names them, publishers included: `Developer ID Application`, `Developer ID Installer`, and every other publisher name are not secrets. Only personal development certificates, `Apple Development`, `Mac Developer`, and `iPhone Developer`, have the name replaced by `<developer>`; the Team ID stays. The current user's full name is masked as `<developer>` wherever it appears. The current numeric user id inside collected names and paths, for example a launchd label, becomes `<uid>`.
- Never write the account name, full name, or host name. The report shows only the machine alias.

## Stage 1: collect

No network. Writes only the snapshot file.

macOS:

```bash
zsh -f <skill>/scripts/collect-macos.zsh <snapshot-folder>/<machine-alias>-inventory-<date>-v<N>.json <machine-alias>
```

Windows:

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File <skill>/scripts/collect-windows.ps1 -OutputPath <path> [-MachineAlias <alias>]
```

- `<skill>` is this skill's folder. The output folder must exist; the macOS script refuses to overwrite an existing file.
- Both scripts close stdin, apply a 60-second timeout per command, never install, upgrade, or remove anything, and do not run `spctl` or `winget`.
- The macOS script runs no `brew` subcommand: it reads Homebrew formulae and casks from the `Cellar` and `Caskroom` folders and their install receipts, because any brew command may download Homebrew's package index, for example on the first run after a macOS upgrade. Do not run `brew` commands yourself in stages 1, 2, 4, or 5. The one exception, at any stage and before consent: `brew --cache` with no other argument, which only prints the default cache path; Homebrew's `brew.sh` answers it before any update or download.
- On Windows, `Get-AuthenticodeSignature` may check certificate revocation over the network, so offline collection on Windows is best effort.
- The Windows script has been run on Windows 11 with Windows PowerShell 5.1.
- The macOS script prints its progress and the final line `collect-macos: done: <n> items from <m> sources` on stderr; the Windows script prints its final line on stdout.
- Keep the scripts' output, stderr included, in memory or write it inside the output folder; never to another location.

Then confirm the file parses:

```bash
osascript -l JavaScript -e 'function run(a){ObjC.import("Foundation");JSON.parse($.NSString.stringWithContentsOfFileEncodingError(a[0],$.NSUTF8StringEncoding,null).js);return "OK"}' <snapshot-file>
```

```powershell
Get-Content -Raw -Encoding UTF8 <snapshot-file> | ConvertFrom-Json | Out-Null; 'OK'
```

Read `sources` and note every `missing` or `error` entry, and every `ok` entry whose note lists missing or failed parts, for section ④.

## Stage 2: write the report

No network. Reads the snapshot; writes report version `<N>`.

1. Apply the offline rules in `references/risk-rules.md` to every item: signatures, autostart location, and `latest_known` where the snapshot has it. On macOS, Homebrew newer versions come only from stage 3.
2. Fill `references/report-template.md`; in a 追蹤更新 run add the comparison columns to ② and ③. Sections ③ and ④ are complete; ① and ② hold only offline findings; ④ lists each online lookup as not yet run; ⑤ lists the snapshot when it sits outside the report folder.
3. Copy `references/regenerate-sop.md` into the report folder; the report links to it with a relative link.
4. Write the `.html` too when the user chose it.
5. Run the privacy check below.

## Stage 3: look up risk online

Network only with the user's consent, asked every time this stage runs.

1. Build the consent prompt from `references/risk-rules.md`: for each lookup, the hosts, what is sent with counts, the exact local path that will be written, and the estimated size. Wait for the answer.
2. Agreed: run the lookups in `references/risk-rules.md`: OSV, endoflife.date, and on macOS `brew outdated` with Homebrew's package index downloaded into `cache/homebrew/`, on Windows `winget upgrade --source winget --disable-interactivity`. Save every response in the dedicated cache, check the before and after listings that `risk-rules.md` names, and write `<snapshot base name>-risk.json` next to the snapshot. Never change the snapshot.
3. Declined or no answer: no network, no dedicated cache, and no `-risk.json`. Keep offline judgments only; section ④ records that the user declined each online lookup.

## Stage 4: update the report

No network. Update version `<N>` in place with the stage 3 results: ①, ②, the risk column in ③, the comparison columns in a 追蹤更新 run, ④, and ⑤.

1. Record in ⑤ and `-risk.json` `files` each cache folder and each changed subfolder of a tool's own location, with file count, total size, and source host or 本機產生.
2. Delete the dedicated cache folder, then mark its rows in ⑤ as deleted.
3. Run the privacy check again.

## Stage 5: later runs

- By default a later run creates version `<N+1>`: new snapshot, new report, new SOP copy; older versions stay unchanged. Stages 1 to 4 run again for the new version.
- Ask the user which kind of report, unless they already said:
  - **追蹤更新**: based on the previous version's snapshot and `-risk.json`. ② and ③ get two more columns at the end, 上一版版本 and 修復狀態, by the comparison rules in `references/report-template.md`. There is no separate comparison section.
  - **全新報告**: independent of earlier versions; no comparison and no comparison columns.
- A first version is always 全新報告. The metadata row 報告類型 states which kind the report is.
- Stage 3 asks for consent again.
- Changes to an earlier check's report go into a new version, never into the earlier one ([Versions](#versions)).

## Versions

One check is one version: stages 1 to 4 of one run produce version `<N>`.

- Version `<N>` is the finished report as soon as the check ends: when stage 4 ends, or, when the user declined the online lookups, once section ④ records the decline. It is never a draft: do not present it as one and do not ask the user to confirm it as final.
- Within the same check, when the user questions the report or asks for a change, discuss it and update version `<N>` in place: the report files, the `.html` when there is one, and `-risk.json` when a lookup result changes. Set the metadata row 報告更新時間, then run the privacy check again.
- Create version `<N+1>` only when the user asks for a new version, or for a later run (stage 5).
- Inside a run, the version folder is handed over when the check ends, and changes within the same check stay in it. `deliverables-guide` § Versions lets a domain skill that delivers in its own units set its own handover point; its rule that a handed-over version never changes gives way here, as its § Relation to other skills allows when the user decides otherwise: this skill's rule is that decision.

## Privacy check before handing over

Run on the snapshot, `-risk.json`, and every report file; report only labeled hit counts, never the matched values. Every count must be 0.

macOS, with `<files>` the files to check:

```bash
c() { [ -n "$3" ] && printf '%-16s %s\n' "$1" "$(cat <files> | grep -o $2 -e "$3" | wc -l | tr -d ' ')"; }
c account -iwF "$(id -un)"
c full-name -iF "$(id -F)"
c computer-name -iF "$(scutil --get ComputerName)"
c local-host-name -iF "$(scutil --get LocalHostName)"
c host-name -iF "$(hostname)"
c home -F /Users/
c user-id -E "(^|[._/-])$(id -u)([._/-]|\$)"
c documents -F /Documents/
c desktop -F /Desktop/
c downloads -F /Downloads/
c icloud -F "/Library/Mobile Documents/"
c cloud-storage -F /Library/CloudStorage/
```

Windows:

```powershell
foreach ($v in @($env:USERNAME, $env:COMPUTERNAME, $env:USERPROFILE, $env:OneDrive, '\Documents\', '\Desktop\', '\Downloads\') | Where-Object { $_ }) { (Select-String -Path <files> -Pattern $v -SimpleMatch -AllMatches | ForEach-Object { $_.Matches.Count } | Measure-Object -Sum).Sum }
```

Also confirm every `install_path` starting with `~/` or `~\` is in the allowlist above or is `~/<user-content>/…`, and that the `.html` contains no `http://` or `https://`.

## Handing over

Inside a run, follow `deliverables-guide` for the folder and its index: list the files in the version folder and mark the version `handed-over` in `deliverables/README.md` when the check ends ([Versions](#versions)), without waiting for a confirmation. Changes within the same check update that version ([Versions](#versions)). Outside a run, give the user the report path and the files next to it.
