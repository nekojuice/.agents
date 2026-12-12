# Snapshot schema v1

The JSON file written in stage 1 by `scripts/collect-macos.zsh` and `scripts/collect-windows.ps1`. Both collectors follow this schema; reports read only this file and its `-risk.json`.

## Schema

The block below is the settled schema text, kept verbatim; its comments are in Traditional Chinese.

```json
{
  "schema_version": "1",
  "collector": { "name": "collect-macos.zsh | collect-windows.ps1", "version": "1.0" },
  "collected_at": "YYYY-MM-DDTHH:mm:ss±HH:MM",
  "machine_alias": "mac-01",
  "platform": { "os": "macos | windows", "version": "", "build": "", "arch": "" },
  "sources": [
    { "id": "brew", "status": "ok | missing | error", "item_count": 0, "note": "" }
  ],
  "items": [
    {
      "category": "app | package-manager | runtime | global-package | editor-extension | autostart | system-extension",
      "source": "applications-dir | brew-formula | brew-cask | mas | registry-uninstall | appx | winget | scoop | choco | npm | pnpm | yarn | bun | uv-tool | pipx | pip | gem | cargo | uv-python | version-manager | path-command | java-home | py-launcher | dotnet-cli | vscode | cursor | windsurf | launchd | run-key | scheduled-task | service | systemextensionsctl",
      "ecosystem": "npm | PyPI | RubyGems | crates.io | Go | null",
      "name": "",
      "id": "bundle id / package id / extension id / null",
      "version": "",
      "latest_known": "本機已知的新版，無則 null",
      "publisher": "null 或發行者",
      "install_path": "~ 開頭或系統路徑，無則 null",
      "signature": { "status": "valid | invalid | unsigned | unknown | not-checked", "signer": "null 或簽署者" }
    }
  ]
}
```

- 腳本參數：輸出檔路徑（必填）、機器代號（選填）。
- 字串一律 UTF-8，檔案不含 BOM；家目錄、使用者名稱、主機名稱、個人簽章姓名依 SKILL.md 的隱私規則處理後才寫出。
- `source: winget` 不出現在階段 1 快照；階段 3 的 winget 結果寫入 `-risk.json`。對應方式：winget 列出的名稱與登錄檔 `DisplayName` 不分大小寫完全相同者視為同一項；對應不到的 winget 列另列為 `source: winget` 的項目顯示於報告 ②。
- `-risk.json` 格式見 `references/risk-rules.md`：每筆含 item 的 `source`＋`name`＋`version`、查詢來源（osv／endoflife／winget／brew-outdated）、結果（漏洞 id 清單、EOL 日期、可用新版）、查詢時間。
- 執行環境來源：`path-command`＝PATH 上指令的版本輸出；`java-home`＝`/usr/libexec/java_home`；`py-launcher`＝Windows `py -0p`；`dotnet-cli`＝`dotnet --list-sdks/--list-runtimes`。
- brew cask 與 `/Applications` 同一 app：保留兩筆（不同 category），報告層合併顯示，避免腳本端猜測對應。


## Field notes

### File

- UTF-8 without BOM, one JSON object, pretty-printed.
- `collected_at` is local time with offset, for example `2025-01-15T09:30:00+01:00`.
- Every nullable field is `null` when unknown or not applicable, never an empty string. `version` is `null` when the source gives no version.

### `sources`

- One entry per source the collector attempted, listed even when nothing was found.
- `id` uses the item `source` values. A source that yields several kinds of item still has one entry, for example `brew-formula` and `brew-cask`.
- `status`:

| Value | Meaning |
| --- | --- |
| `ok` | The source ran; `item_count` may be 0 |
| `missing` | The tool or folder is not on this computer |
| `error` | The tool exists but failed, timed out, or was not run for safety; `note` gives a short reason |

- `item_count` equals the number of items whose `source` is this `id`.
- `note` is a short reason or summary: `timeout`, `exit <code>`, `not-cached` for an uncached corepack shim, `command is inside a user folder; not run`, or a list such as `missing: <tool>, <tool>`. It never contains a path inside the home folder.

### `items` by source on macOS

| `source` | `category` | `name` | `id` | `version` | `publisher` | `install_path` | `signature` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `applications-dir` | `app` | bundle folder name without `.app` | `CFBundleIdentifier` | `CFBundleShortVersionString`, else `CFBundleVersion` | `null` | app bundle | `codesign` result |
| `brew-formula` | `package-manager` | formula name, from the `Cellar` folder | full name, with tap for non-core | keg folder name, one item per installed version | tap from the keg's install receipt, or `null` | `<prefix>/Cellar/<name>/<version>` | `not-checked` |
| `brew-cask` | `package-manager` | cask token, from the `Caskroom` folder; alias links skipped | full token | newest version folder under `.metadata` | tap from the cask's install receipt, or `null` | `<prefix>/Caskroom/<token>/<version>` | `not-checked` |
| `mas` | `package-manager` | app name | App Store id | version | `null` | `null` | `not-checked` |
| `path-command` | `runtime` | command: `node`, `python3`, `ruby`, `go`, `rustc`, `php`; on Windows also `python` and `java` | `null` | parsed from the version output | `null` | command path on `PATH` | `not-checked` |
| `dotnet-cli` | `runtime` | `.NET SDK` or runtime name | `null` | version | `null` | path printed by `dotnet` | `not-checked` |
| `java-home` | `runtime` | JVM name | `null` | JVM version | vendor | JDK home | `not-checked` |
| `uv-python` | `runtime` | implementation, for example `cpython` | uv key | version | `null` | interpreter path | `not-checked` |
| `version-manager` | `runtime` | tool, for example `node`, `python` | manager: `nvm`, `pyenv`, `rbenv`, `asdf`, `mise`, `volta`, `fnm`, `sdkman` | version folder name | `null` | version folder | `not-checked` |
| `npm` | `global-package` | package name | `null` | version | `null` | package folder | `not-checked` |
| `pnpm`, `yarn`, `bun` | `global-package` | package name | `null` | version | `null` | `null` | `not-checked` |
| `uv-tool`, `pipx` | `global-package` | package name | `null` | version | `null` | `null` | `not-checked` |
| `pip` | `global-package` | package name | `null` | version | `null` | the interpreter that listed it | `not-checked` |
| `gem` | `global-package` | gem name | `null` | version, one item per installed version | `null` | `null` | `not-checked` |
| `cargo` | `global-package` | crate name | `null` | version | `null` | `null` | `not-checked` |
| `vscode`, `cursor`, `windsurf` | `editor-extension` | extension id | extension id | version | publisher part of the id | `null` | `not-checked` |
| `launchd` | `autostart` | `Label`, else plist file name | plist path | `null` | `null` | `Program` or `ProgramArguments[0]`, without arguments | `codesign` result of the executable |
| `systemextensionsctl` | `system-extension` | extension name | bundle id | version before `/` | Team ID | `null` | `not-checked` |

On macOS `latest_known` is always `null`. Homebrew newer versions come from stage 3 (`brew-outdated` in `-risk.json`), because reading them in stage 1 would need a brew command that may download Homebrew's package index.

Linked or local-path packages (npm link, pnpm `link:` or `file:`, `cargo install --path`): `ecosystem` is `null`. When the target folder is a usual install location (home allowlist, Homebrew prefix, `/usr`, `/usr/local`, `/opt/local`, `/Library`, `/Applications`, `/System`), `name` is the package name and `install_path` the target; otherwise `name` is `<linked-local-package>` and `id` and `install_path` are `null`. A cargo crate installed from git keeps its name with `ecosystem` `null`; the source URL is not kept.

`ecosystem` is `npm` for `npm`, `pnpm`, `yarn`, `bun`; `PyPI` for `pip`, `pipx`, `uv-tool`; `RubyGems` for `gem`; `crates.io` for `cargo`; `null` otherwise, and `null` for linked or local-path packages. Only items with a non-null `ecosystem` are sent to OSV in stage 3.

Windows item mapping is defined by `scripts/collect-windows.ps1`; it uses the same fields and the Windows `source` values in the schema.

### `signature`

| `status` | Meaning |
| --- | --- |
| `valid` | Signature verifies |
| `invalid` | Signature present but fails to verify; on Windows every Authenticode status other than `Valid` and `NotSigned`, including `UnknownError` |
| `unsigned` | No signature |
| `unknown` | Executable missing, path not absolute, or check timed out |
| `not-checked` | Not applicable, or the file is in a protected user location |

`signer` is the first signing authority, for example `Developer ID Application: <organization> (<TEAMID>)`, `Apple Mac OS Application Signing`, or `ad-hoc` for a signature without an identity.

### Masked values

| Value | Where | Meaning |
| --- | --- | --- |
| `~` | any path | The current user's home folder |
| `~/<user-content>/…` | `install_path`, `id` | A home location outside the install-location allowlist; not opened |
| `<developer>` | `signature.signer` | The name in a personal development certificate (`Apple Development`, `Mac Developer`, `iPhone Developer`), or the current user's full name anywhere in a signer; the Team ID stays. `Developer ID Application`, `Developer ID Installer`, and other publisher names are written as they are |
| `<linked-local-package>` | `name` | A global package linked or installed from a folder that is not a usual install location |
| `<user>` | Windows: `name`, `id`, `install_path`, `publisher`, `note` | The current account name or the user's full name; in `signature.signer` it becomes `<developer>` |
| `<host>` | Windows: same fields | The computer's host name |
| `<sid>` | Windows: same fields | A user security identifier (`S-1-5-21-…`, `S-1-12-1-…`) |
| `<other-profile>/<user-content>/…` | Windows: `install_path` | A location inside another user's profile; not opened |
| `<uid>` | `name`, `id`, `install_path`, `publisher`, `signature.signer`, `note` | The current numeric user id as a whole token between `.`, `_`, `/`, `-`, for example in a launchd label |
