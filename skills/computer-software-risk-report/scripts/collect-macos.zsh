#!/bin/zsh -f
# computer-software-risk-report: stage 1 collector for macOS.
#
# Usage: zsh -f collect-macos.zsh <output.json> [machine-alias]
#
# Offline and read-only. Writes only <output.json> (refuses to overwrite).
# Installs, upgrades, and removes nothing, and runs no brew subcommand
# (Homebrew is read from its Cellar and Caskroom folders). Every external
# command runs with stdin closed and a per-command timeout. Output follows
# snapshot schema v1 (references/snapshot-schema.md). Home paths become "~",
# folders outside the install-location allowlist become "~/<user-content>/…",
# the numeric user id becomes "<uid>", and the account name, full name, and
# host name are never written.

emulate -R zsh
setopt extended_glob null_glob pipe_fail no_clobber
zmodload zsh/zselect zsh/datetime || { print -u2 "collect-macos: zsh modules zselect/datetime unavailable"; exit 1 }

readonly COLLECTOR_NAME="collect-macos.zsh"
readonly COLLECTOR_VERSION="1.0"
readonly TIMEOUT_SECS=60
readonly US=$'\x1f'
readonly MASKED="~/<user-content>/…"

# ---------------------------------------------------------------- arguments
if (( $# < 1 || $# > 2 )); then
  print -u2 "usage: zsh -f collect-macos.zsh <output.json> [machine-alias]"
  exit 2
fi
OUTPUT_FILE=${1:a}
MACHINE_ALIAS=${2:-mac-01}
if [[ $MACHINE_ALIAS != [A-Za-z0-9._-]## ]]; then
  print -u2 "collect-macos: machine alias may contain only letters, digits, '.', '_' and '-'"
  exit 2
fi
if [[ -e $OUTPUT_FILE ]]; then
  print -u2 "collect-macos: output file already exists; choose a new file name"
  exit 2
fi
if [[ ! -d ${OUTPUT_FILE:h} || ! -w ${OUTPUT_FILE:h} ]]; then
  print -u2 "collect-macos: output folder does not exist or is not writable"
  exit 2
fi

# ------------------------------------------------- no network, no prompts
exec </dev/null
cd / || exit 1

export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_ENV_HINTS=1
export PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_INPUT=1
export NO_UPDATE_NOTIFIER=1 npm_config_update_notifier=false
export COREPACK_ENABLE_NETWORK=0 COREPACK_ENABLE_DOWNLOAD_PROMPT=0
export UV_OFFLINE=1 RUSTUP_AUTO_INSTALL=0 MISE_OFFLINE=1
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
unset VIRTUAL_ENV PYTHONPATH PYTHONHOME

# ------------------------------------------------------------ identity data
# Used only to mask values in memory; never written.
HOME_DIR=${HOME%/}
HOME_REAL=${HOME_DIR:A}
FULLNAME=$(id -F 2>/dev/null)
UID_NUM=$(id -u 2>/dev/null)

# Install locations inside the home folder that may be shown (lowercase).
ALLOW_REL=(library applications .local .cargo .rustup .bun .nvm .volta .fnm .pyenv .rbenv
           .asdf .sdkman .dotnet go/bin .vscode .cursor .windsurf)
DENY_REL=("library/mobile documents" library/cloudstorage)

# ------------------------------------------------------------------ state
typeset -a ITEMS SRC_ORDER
typeset -A SRC_STATUS SRC_NOTE SRC_COUNT
CMD_OUT="" RC=0 JXA_OUT="" BREW_PREFIX=""

# --------------------------------------------------------- JSON via JXA
read -r -d '' JXA_SRC <<'JXA'
function run(argv) {
  ObjC.import('Foundation');
  var data = $.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile;
  var str = $.NSString.alloc.initWithDataEncoding(data, $.NSUTF8StringEncoding);
  var text = str.isNil() ? '' : str.js;
  var US = '\u001f';
  var mode = argv[0];
  function clean(v) { return (v === undefined || v === null) ? '' : String(v).replace(/[\u0000-\u001f\u007f]/g, ' '); }
  function row(a) { return a.map(clean).join(US); }
  function parse(t) { var i = t.search(/[\[{]/); if (i < 0) throw new Error('no json'); return JSON.parse(t.slice(i)); }
  if (mode === 'assemble') { return assemble(argv, text); }
  if (mode === 'brew-receipts') {
    // stdin: one INSTALL_RECEIPT.json path per line; output: path, tap. Local files only.
    return text.split('\n').filter(function (l) { return l !== ''; }).map(function (path) {
      var tap = '';
      try {
        var s = $.NSString.stringWithContentsOfFileEncodingError(path, $.NSUTF8StringEncoding, null);
        if (!s.isNil()) { tap = ((JSON.parse(s.js).source) || {}).tap || ''; }
      } catch (e) { tap = ''; }
      return row([path, tap]);
    }).join('\n');
  }
  try {
    var j = parse(text), out = [];
    if (mode === 'npm') {
      var d = j.dependencies || {};
      Object.keys(d).forEach(function (n) { out.push(row([n, d[n].version])); });
    } else if (mode === 'pnpm') {
      (Array.isArray(j) ? j : [j]).forEach(function (r) { var d = r.dependencies || {}; Object.keys(d).forEach(function (n) { out.push(row([n, d[n].version, d[n].path])); }); });
    } else if (mode === 'pipx') {
      var v = j.venvs || {};
      Object.keys(v).forEach(function (k) { var m = ((v[k].metadata || {}).main_package) || {}; out.push(row([m.package || k, m.package_version])); });
    } else if (mode === 'pip') {
      j.forEach(function (p) { out.push(row([p.name, p.version])); });
    } else if (mode === 'uv-python') {
      j.forEach(function (p) { out.push(row([p.implementation, p.version, p.path, p.key])); });
    } else {
      return '!parse-error';
    }
    return out.join('\n');
  } catch (e) {
    return '!parse-error';
  }
}
function assemble(argv, text) {
  var US = '\u001f';
  var homes = [argv[8], argv[9]].filter(function (h) { return h && h.length > 1; });
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  var res = homes.map(function (h) { return new RegExp(esc(h) + '(?=/|$|[^A-Za-z0-9._-])', 'g'); });
  // The numeric user id as a whole token between . _ / - (for example launchd labels) becomes <uid>.
  var uidRe = (argv[10] && /^[0-9]+$/.test(argv[10])) ? new RegExp('(^|[._/-])' + argv[10] + '(?=$|[._/-])', 'g') : null;
  function scrub(s) {
    res.forEach(function (r) { s = s.replace(r, '~'); });
    if (uidRe) { s = s.replace(uidRe, '$1<uid>'); }
    return s;
  }
  function nz(v) { v = scrub(v || ''); return v === '' ? null : v; }
  function nv(v) { v = v || ''; return v === '' ? null : v; }
  var sources = [], items = [];
  text.split('\n').forEach(function (line) {
    if (line === '') return;
    var f = line.split(US);
    if (f[0] === 'S') {
      sources.push({ id: f[1], status: f[2], item_count: parseInt(f[3], 10) || 0, note: scrub(f[4] || '') });
    } else if (f[0] === 'I') {
      items.push({
        category: f[1], source: f[2], ecosystem: nz(f[3]), name: scrub(f[4] || ''), id: nz(f[5]),
        version: nv(f[6]), latest_known: nv(f[7]), publisher: nz(f[8]), install_path: nz(f[9]),
        signature: { status: f[10] || 'not-checked', signer: nz(f[11]) }
      });
    }
  });
  var doc = {
    schema_version: '1',
    collector: { name: argv[1], version: argv[2] },
    collected_at: argv[3],
    machine_alias: argv[4],
    platform: { os: 'macos', version: argv[5], build: argv[6], arch: argv[7] },
    sources: sources,
    items: items
  };
  return JSON.stringify(doc, null, 2);
}
JXA

# jxa <mode>: parse $CMD_OUT into US-separated rows in $JXA_OUT.
jxa() {
  JXA_OUT=$(print -rn -- "$CMD_OUT" | /usr/bin/osascript -l JavaScript -e "$JXA_SRC" "$@" 2>/dev/null)
  [[ $? -eq 0 && $JXA_OUT != '!parse-error' ]]
}

# ------------------------------------------------------ command execution
_kill_tree() {
  local c
  for c in ${(f)"$(/usr/bin/pgrep -P $1 2>/dev/null)"}; do _kill_tree $c; done
  kill -TERM $1 2>/dev/null
}

# _timed <merge-stderr 0|1> <command...>: stdin closed, killed after TIMEOUT_SECS (status 124).
_timed() {
  local merge=$1; shift
  if (( merge )); then
    "$@" </dev/null 2>&1 &
  else
    "$@" </dev/null 2>/dev/null &
  fi
  local pid=$! ticks=0
  while kill -0 $pid 2>/dev/null; do
    if (( ticks >= TIMEOUT_SECS * 10 )); then
      _kill_tree $pid
      wait $pid 2>/dev/null
      return 124
    fi
    zselect -t 10
    (( ticks++ ))
  done
  wait $pid
}

# run [-e] <command...>: output in $CMD_OUT, status in $RC. -e also captures stderr.
run() {
  local merge=0
  if [[ $1 == -e ]]; then merge=1; shift; fi
  CMD_OUT=$(_timed $merge "$@")
  RC=$?
}

# Short failure reason without personal data.
fail_note() {
  if (( RC == 124 )); then REPLY="timeout"; else REPLY="exit $RC"; fi
}

# ---------------------------------------------------------- path privacy
# _home_rel <path>: REPLY = path relative to the home folder; status 1 when outside it.
_home_rel() {
  local p=${1#/System/Volumes/Data} h
  for h in $HOME_DIR $HOME_REAL; do
    [[ -z $h || $h == / ]] && continue
    if [[ ${(L)p} == ${(L)h} ]]; then REPLY=""; return 0; fi
    if [[ ${(L)p} == ${(Lb)h}/* ]]; then REPLY=${p[${#h}+2,-1]}; return 0; fi
  done
  return 1
}

_allowed_rel() {
  local r=${(L)1} d
  [[ -z $r ]] && return 1
  for d in $DENY_REL; do [[ $r == $d || $r == $d/* ]] && return 1; done
  for d in $ALLOW_REL; do [[ $r == $d || $r == $d/* ]] && return 0; done
  return 1
}

# is_protected <path>: status 0 when the path, or what it resolves to, is a
# home-folder location outside the allowlist.
is_protected() {
  local p
  [[ -z $1 ]] && return 1
  for p in $1 ${1:A}; do
    if _home_rel $p; then _allowed_rel "$REPLY" || return 0; fi
  done
  return 1
}

# mask_path <path>: REPLY = path safe to write.
mask_path() {
  local p=$1
  if [[ -z $p ]]; then REPLY=""; return; fi
  if is_protected $p; then REPLY=$MASKED; return; fi
  if _home_rel $p; then REPLY="~${REPLY:+/$REPLY}"; return; fi
  REPLY=${p#/System/Volumes/Data}
}

# normal_location <path>: status 0 when the resolved path is a usual install
# location: the home allowlist, the Homebrew prefix, or a system folder.
normal_location() {
  local p r
  [[ -z $1 ]] && return 1
  p=${1:A}
  if _home_rel $p; then _allowed_rel "$REPLY"; return; fi
  for r in $BREW_PREFIX /opt/homebrew /usr/local /opt/local /Library /Applications /usr /System; do
    [[ -n $r && ( $p == $r || $p == $r/* ) ]] && return 0
  done
  return 1
}

# add_linked <source> <name> <version> <target>: a package linked or installed
# from a local folder. Outside a usual install location it keeps only its
# version: name <linked-local-package>, no id, ecosystem, or path.
add_linked() {
  if normal_location "$4"; then
    add_item global-package $1 "" "$2" "" "$3" "" "" "${4:A}" not-checked ""
  else
    add_item global-package $1 "" "<linked-local-package>" "" "$3" "" "" "" not-checked ""
  fi
}

# mask_signer <authority>: REPLY = signer, with the name in a personal
# development certificate (Apple Development, Mac Developer, iPhone Developer)
# replaced by <developer>; the Team ID stays. Developer ID and every other
# publisher name stay as they are. The current user's full name is masked
# wherever it appears.
mask_signer() {
  local s=$1
  REPLY=$s
  if [[ $s =~ '^(Apple Development|Mac Developer|iPhone Developer): .+ \(([A-Z0-9]+)\)$' ]]; then
    REPLY="$match[1]: <developer> ($match[2])"
  elif [[ $s =~ '^(Apple Development|Mac Developer|iPhone Developer): ' ]]; then
    REPLY="$match[1]: <developer>"
  fi
  [[ -n $FULLNAME ]] && REPLY=${REPLY//${(b)FULLNAME}/<developer>}
}

# ------------------------------------------------------------- recording
# add_item category source ecosystem name id version latest publisher path sig-status signer
add_item() {
  local -a f
  local x
  mask_path "$9"
  local masked_path=$REPLY
  for x in "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$8" "$masked_path" "${10:-not-checked}" "${11}"; do
    f+=("${x//[[:cntrl:]]/ }")
  done
  ITEMS+=("I$US${(pj:$US:)f}")
  (( SRC_COUNT[$2]++ ))
}

# set_source id status note
set_source() {
  (( ${SRC_ORDER[(Ie)$1]} )) || SRC_ORDER+=($1)
  SRC_STATUS[$1]=$2
  SRC_NOTE[$1]=${3//[[:cntrl:]]/ }
}

progress() { print -u2 "collect-macos: $1"; }

# find_cmd <name> [fallback paths...]: REPLY = usable path, or "" when missing.
# FIND_SKIPPED=1 when the command exists only inside a protected home location.
find_cmd() {
  local name=$1 p
  shift
  FIND_SKIPPED=0
  REPLY=""
  for p in $(whence -pa $name 2>/dev/null) "$@"; do
    [[ -x $p && ! -d $p ]] || continue
    if is_protected $p; then FIND_SKIPPED=1; continue; fi
    REPLY=$p
    return 0
  done
  return 1
}

# Executables provided as Command Line Tools placeholders must not run without CLT.
clt_ok() {
  case $1 in
    /usr/bin/python3|/usr/bin/pip3|/usr/bin/git)
      /usr/bin/xcode-select -p >/dev/null 2>&1 </dev/null || return 1 ;;
  esac
  return 0
}

# corepack_uncached <path> <pm>: status 0 for a corepack shim whose package manager is not cached.
corepack_uncached() {
  local real=${1:A} home=${COREPACK_HOME:-$HOME_DIR/.cache/node/corepack}
  [[ $real == */corepack/* ]] || return 1
  [[ -n $(print -l $home/$2(N/) $home/v1/$2(N/)) ]] && return 1
  return 0
}

# Shared handling for a single-command source; sets REPLY to the command path.
# Returns 1 (and records the source) when the command cannot be used.
need_cmd() {
  local src=$1 name=$2
  shift 2
  if ! find_cmd $name "$@"; then
    if (( FIND_SKIPPED )); then set_source $src error "command is inside a user folder; not run"
    else set_source $src missing ""; fi
    return 1
  fi
  return 0
}

version_of() {
  REPLY=""
  [[ $1 =~ '[0-9]+(\.[0-9]+)+' ]] && REPLY=$MATCH
}

# --------------------------------------------------------- code signature
# sig_check <path>: sets SIG_STATUS and SIG_SIGNER (codesign only; offline).
sig_check() {
  local p=$1 line auth="" adhoc=0
  SIG_STATUS=unknown SIG_SIGNER=""
  if is_protected $p; then SIG_STATUS=not-checked; return; fi
  [[ -n $p && -e $p ]] || return
  run -e /usr/bin/codesign --verify "$p"
  if (( RC == 0 )); then
    SIG_STATUS=valid
  elif (( RC == 124 )); then
    SIG_STATUS=unknown
  elif [[ $CMD_OUT == *"not signed at all"* ]]; then
    SIG_STATUS=unsigned
    return
  else
    SIG_STATUS=invalid
  fi
  run -e /usr/bin/codesign -dv --verbose=2 "$p"
  for line in ${(f)CMD_OUT}; do
    case $line in
      Authority=*) [[ -z $auth ]] && auth=${line#Authority=} ;;
      Signature=adhoc) adhoc=1 ;;
    esac
  done
  if [[ -n $auth ]]; then
    mask_signer "$auth"
    SIG_SIGNER=$REPLY
  elif (( adhoc )); then
    SIG_SIGNER="ad-hoc"
  fi
}

plist_get() {
  run /usr/libexec/PlistBuddy -c "Print :$2" "$1"
  if (( RC == 0 )); then REPLY=${CMD_OUT%%$'\n'*}; else REPLY=""; fi
}

# ============================================================ collectors

collect_apps() {
  progress "applications"
  local base app info ver bid
  local -a apps
  for base in /Applications $HOME_DIR/Applications; do
    [[ -d $base ]] || continue
    apps+=($base/*.app(N) $base/^*.app/*.app(N))
  done
  for app in $apps; do
    info=$app/Contents/Info.plist
    ver="" bid=""
    if [[ -f $info ]]; then
      plist_get $info CFBundleShortVersionString; ver=$REPLY
      [[ -z $ver ]] && { plist_get $info CFBundleVersion; ver=$REPLY }
      plist_get $info CFBundleIdentifier; bid=$REPLY
    fi
    sig_check $app
    add_item app applications-dir "" "${${app:t}%.app}" "$bid" "$ver" "" "" "$app" "$SIG_STATUS" "$SIG_SIGNER"
  done
  set_source applications-dir ok ""
}

# Homebrew is read offline from its Cellar and Caskroom folders and install
# receipts. No brew subcommand runs: any of them may download Homebrew API
# data, for example after a macOS upgrade.
collect_brew() {
  progress "homebrew"
  local p brew prefix="" keg ver tap meta full row
  local -a kegs casks receipts f vers
  local -A taps
  for p in $(whence -pa brew 2>/dev/null) /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [[ -x $p ]] || continue
    [[ -d ${p:h:h}/Cellar || -d ${p:h:h}/Caskroom ]] && { prefix=${p:h:h}; break }
  done
  if [[ -z $prefix ]]; then
    set_source brew-formula missing ""
    set_source brew-cask missing ""
    return
  fi
  if is_protected $prefix; then
    set_source brew-formula error "Homebrew prefix is inside a user folder; not read"
    set_source brew-cask error "Homebrew prefix is inside a user folder; not read"
    return
  fi
  BREW_PREFIX=$prefix

  kegs=($prefix/Cellar/*/*(N/))
  for meta in $prefix/Caskroom/*(N/); do
    vers=($meta/.metadata/*(N/om))
    [[ $#vers -eq 0 ]] && vers=($meta/^.metadata(N/om))
    (( $#vers )) && casks+=("$meta$US${vers[1]:t}")
  done
  receipts=($^kegs/INSTALL_RECEIPT.json(N) $prefix/Caskroom/*/.metadata/INSTALL_RECEIPT.json(N))
  if (( $#receipts )); then
    CMD_OUT=${(F)receipts}
    if jxa brew-receipts; then
      for row in ${(f)JXA_OUT}; do
        f=("${(@ps:$US:)row}")
        taps[$f[1]]=$f[2]
      done
    fi
  fi

  for keg in $kegs; do
    tap=${taps[$keg/INSTALL_RECEIPT.json]}
    full=${keg:h:t}
    [[ -n $tap && $tap != homebrew/core ]] && full=$tap/${keg:h:t}
    add_item package-manager brew-formula "" "${keg:h:t}" "$full" "${keg:t}" "" "$tap" "$keg" not-checked ""
  done
  set_source brew-formula ok ""

  for row in $casks; do
    meta=${row%%$US*} ver=${row#*$US}
    tap=${taps[$meta/.metadata/INSTALL_RECEIPT.json]}
    full=${meta:t}
    [[ -n $tap && $tap != homebrew/cask ]] && full=$tap/${meta:t}
    add_item package-manager brew-cask "" "${meta:t}" "$full" "$ver" "" "$tap" "$meta/$ver" not-checked ""
  done
  set_source brew-cask ok ""
}

collect_mas() {
  progress "mas"
  need_cmd mas mas || return
  run $REPLY list
  if (( RC != 0 )); then fail_note; set_source mas error "$REPLY"; return; fi
  local line
  for line in ${(f)CMD_OUT}; do
    if [[ $line =~ '^[[:space:]]*([0-9]+)[[:space:]]+(.*[^[:space:]])[[:space:]]+\(([^)]*)\)[[:space:]]*$' ]]; then
      add_item package-manager mas "" "$match[2]" "$match[1]" "$match[3]" "" "" "" not-checked ""
    fi
  done
  set_source mas ok ""
}

collect_path_runtimes() {
  progress "language runtimes"
  local cmd p any=0
  local -a missing skipped failed
  for cmd in node python3 ruby go rustc php; do
    if ! find_cmd $cmd; then
      if (( FIND_SKIPPED )); then skipped+=($cmd); else missing+=($cmd); fi
      continue
    fi
    p=$REPLY
    if ! clt_ok $p; then missing+=($cmd); continue; fi
    if [[ $cmd == go ]]; then run -e $p version; else run -e $p --version; fi
    if (( RC != 0 )); then failed+=($cmd); continue; fi
    version_of $CMD_OUT
    add_item runtime path-command "" $cmd "" "$REPLY" "" "" "$p" not-checked ""
    any=1
  done
  local note=""
  (( $#missing )) && note+="missing: ${(j:, :)missing}; "
  (( $#skipped )) && note+="inside a user folder, not run: ${(j:, :)skipped}; "
  (( $#failed )) && note+="failed: ${(j:, :)failed}; "
  note=${note%; }
  if (( any )); then set_source path-command ok "$note"
  elif (( $#failed )); then set_source path-command error "$note"
  else set_source path-command missing "$note"; fi
}

collect_dotnet() {
  progress "dotnet"
  need_cmd dotnet-cli dotnet /usr/local/share/dotnet/dotnet || return
  local dn=$REPLY line ok=0
  run $dn --list-sdks
  if (( RC == 0 )); then
    ok=1
    for line in ${(f)CMD_OUT}; do
      [[ $line =~ '^([^ ]+) \[(.*)\]$' ]] && add_item runtime dotnet-cli "" ".NET SDK" "" "$match[1]" "" "" "$match[2]" not-checked ""
    done
  fi
  run $dn --list-runtimes
  if (( RC == 0 )); then
    ok=1
    for line in ${(f)CMD_OUT}; do
      [[ $line =~ '^([^ ]+) ([^ ]+) \[(.*)\]$' ]] && add_item runtime dotnet-cli "" "$match[1]" "" "$match[2]" "" "" "$match[3]" not-checked ""
    done
  fi
  if (( ok )); then set_source dotnet-cli ok ""; else fail_note; set_source dotnet-cli error "$REPLY"; fi
}

collect_java() {
  progress "java"
  if [[ ! -x /usr/libexec/java_home ]]; then set_source java-home missing ""; return; fi
  run -e /usr/libexec/java_home -V
  if (( RC == 124 )); then set_source java-home error "timeout"; return; fi
  if (( RC != 0 )); then set_source java-home missing "no JDK installed"; return; fi
  local line
  for line in ${(f)CMD_OUT}; do
    if [[ $line =~ '^[[:space:]]+([^ ]+) \(([^)]*)\) "([^"]*)" - "([^"]*)" (/.*)$' ]]; then
      add_item runtime java-home "" "$match[4]" "" "$match[1]" "" "$match[3]" "$match[5]" not-checked ""
    fi
  done
  set_source java-home ok ""
}

typeset -a PY_CANDIDATES

collect_uv_python() {
  progress "uv python"
  need_cmd uv-python uv || return
  local uv=$REPLY row line
  local -a f
  run $uv python list --only-installed --output-format json
  if (( RC == 0 )) && jxa uv-python; then
    for row in ${(f)JXA_OUT}; do
      f=("${(@ps:$US:)row}")
      add_item runtime uv-python "" "$f[1]" "$f[4]" "$f[2]" "" "" "$f[3]" not-checked ""
      [[ -n $f[3] ]] && PY_CANDIDATES+=("$f[3]")
    done
    set_source uv-python ok ""
    return
  fi
  run $uv python list --only-installed
  if (( RC != 0 )); then fail_note; set_source uv-python error "$REPLY"; return; fi
  for line in ${(f)CMD_OUT}; do
    if [[ $line =~ '^([a-z]+)-([0-9][^-]*)-[^[:space:]]+[[:space:]]+(/[^[:space:]]+)' ]]; then
      add_item runtime uv-python "" "$match[1]" "" "$match[2]" "" "" "$match[3]" not-checked ""
      PY_CANDIDATES+=("$match[3]")
    fi
  done
  set_source uv-python ok "text output"
}

# vm_dirs <manager> <tool> <root> : one item per version folder under <root>.
vm_dirs() {
  local mgr=$1 tool=$2 root=$3 d
  [[ -d $root ]] || return 1
  is_protected $root && return 1
  for d in $root/*(N/); do
    add_item runtime version-manager "" "$tool" "$mgr" "${d:t}" "" "" "$d" not-checked ""
  done
  return 0
}

collect_version_managers() {
  progress "version managers"
  local -a found
  local t root
  vm_dirs nvm node ${NVM_DIR:-$HOME_DIR/.nvm}/versions/node && found+=(nvm)
  vm_dirs pyenv python ${PYENV_ROOT:-$HOME_DIR/.pyenv}/versions && found+=(pyenv)
  vm_dirs rbenv ruby ${RBENV_ROOT:-$HOME_DIR/.rbenv}/versions && found+=(rbenv)
  root=${ASDF_DATA_DIR:-$HOME_DIR/.asdf}/installs
  if [[ -d $root ]] && ! is_protected $root; then
    for t in $root/*(N/); do vm_dirs asdf ${t:t} $t; done
    found+=(asdf)
  fi
  root=${MISE_DATA_DIR:-$HOME_DIR/.local/share/mise}/installs
  if [[ -d $root ]] && ! is_protected $root; then
    for t in $root/*(N/); do vm_dirs mise ${t:t} $t; done
    found+=(mise)
  fi
  root=${VOLTA_HOME:-$HOME_DIR/.volta}/tools/image
  if [[ -d $root ]] && ! is_protected $root; then
    for t in $root/*(N/); do vm_dirs volta ${t:t} $t; done
    found+=(volta)
  fi
  for root in ${FNM_DIR:+$FNM_DIR} $HOME_DIR/.local/share/fnm "$HOME_DIR/Library/Application Support/fnm" $HOME_DIR/.fnm; do
    if vm_dirs fnm node $root/node-versions; then found+=(fnm); break; fi
  done
  root=${SDKMAN_DIR:-$HOME_DIR/.sdkman}/candidates
  if [[ -d $root ]] && ! is_protected $root; then
    for t in $root/*(N/); do vm_dirs sdkman ${t:t} $t; done
    found+=(sdkman)
  fi
  if (( $#found )); then set_source version-manager ok "found: ${(j:, :)found}"
  else set_source version-manager missing ""; fi
}

collect_npm() {
  progress "npm"
  need_cmd npm npm || return
  local npm=$REPLY root row
  local -a f
  run $npm ls -g --json --depth=0
  if (( RC == 124 )) || ! jxa npm; then fail_note; set_source npm error "$REPLY"; return; fi
  local rows=$JXA_OUT
  run $npm root -g; root=${CMD_OUT%%$'\n'*}
  for row in ${(f)rows}; do
    f=("${(@ps:$US:)row}")
    if [[ -n $root && -L $root/$f[1] ]]; then
      add_linked npm "$f[1]" "$f[2]" "$root/$f[1]"
    else
      add_item global-package npm npm "$f[1]" "" "$f[2]" "" "" "${root:+$root/$f[1]}" not-checked ""
    fi
  done
  set_source npm ok ""
}

collect_pnpm() {
  progress "pnpm"
  need_cmd pnpm pnpm || return
  local p=$REPLY row
  local -a f
  if corepack_uncached $p pnpm; then set_source pnpm error "not-cached"; return; fi
  run $p ls -g --json
  if (( RC == 124 )) || ! jxa pnpm; then fail_note; set_source pnpm error "$REPLY"; return; fi
  for row in ${(f)JXA_OUT}; do
    f=("${(@ps:$US:)row}")
    if [[ $f[2] == (link|file):* ]]; then
      add_linked pnpm "$f[1]" "" "$f[3]"
    else
      add_item global-package pnpm npm "$f[1]" "" "$f[2]" "" "" "" not-checked ""
    fi
  done
  set_source pnpm ok ""
}

collect_yarn() {
  progress "yarn"
  need_cmd yarn yarn || return
  local y=$REPLY line
  if corepack_uncached $y yarn; then set_source yarn error "not-cached"; return; fi
  run $y global list
  if (( RC != 0 )); then fail_note; set_source yarn error "$REPLY"; return; fi
  for line in ${(f)CMD_OUT}; do
    [[ $line =~ '^info "(.+)@([^@"]+)" has binaries' ]] && add_item global-package yarn npm "$match[1]" "" "$match[2]" "" "" "" not-checked ""
  done
  set_source yarn ok ""
}

collect_bun() {
  progress "bun"
  need_cmd bun bun $HOME_DIR/.bun/bin/bun || return
  local b=$REPLY line
  run $b pm ls -g
  if (( RC != 0 )); then fail_note; set_source bun error "$REPLY"; return; fi
  for line in ${(f)CMD_OUT}; do
    [[ $line =~ '── (.+)@([^@ ]+)[[:space:]]*$' ]] && add_item global-package bun npm "$match[1]" "" "$match[2]" "" "" "" not-checked ""
  done
  set_source bun ok ""
}

collect_uv_tool() {
  progress "uv tool"
  need_cmd uv-tool uv || return
  local uv=$REPLY line
  run $uv tool list
  if (( RC != 0 )); then fail_note; set_source uv-tool error "$REPLY"; return; fi
  for line in ${(f)CMD_OUT}; do
    [[ $line =~ '^([^-[:space:]][^[:space:]]*) v([^[:space:]]+)' ]] && add_item global-package uv-tool PyPI "$match[1]" "" "$match[2]" "" "" "" not-checked ""
  done
  set_source uv-tool ok ""
}

collect_pipx() {
  progress "pipx"
  need_cmd pipx pipx || return
  local row
  local -a f
  run $REPLY list --json
  if (( RC == 124 )) || ! jxa pipx; then fail_note; set_source pipx error "$REPLY"; return; fi
  for row in ${(f)JXA_OUT}; do
    f=("${(@ps:$US:)row}")
    add_item global-package pipx PyPI "$f[1]" "" "$f[2]" "" "" "" not-checked ""
  done
  set_source pipx ok ""
}

collect_pip() {
  progress "pip"
  local py real row ran=0 nopip=0 skipped=0
  local -a cands f
  local -A seen
  find_cmd python3 && cands+=($REPLY)
  [[ -n $BREW_PREFIX ]] && cands+=($BREW_PREFIX/opt/python@*/bin/python3.[0-9]##(N))
  cands+=(${PYENV_ROOT:-$HOME_DIR/.pyenv}/versions/*/bin/python(N)
          ${ASDF_DATA_DIR:-$HOME_DIR/.asdf}/installs/python/*/bin/python(N)
          ${MISE_DATA_DIR:-$HOME_DIR/.local/share/mise}/installs/python/*/bin/python(N)
          $PY_CANDIDATES)
  for py in $cands; do
    [[ -x $py ]] || continue
    real=${py:A}
    (( ${+seen[$real]} )) && continue
    seen[$real]=1
    if is_protected $py || [[ -f ${py:h:h}/pyvenv.cfg ]]; then (( skipped++ )); continue; fi
    clt_ok $py || continue
    run $py -m pip list --format=json
    if (( RC != 0 )) || ! jxa pip; then (( nopip++ )); continue; fi
    (( ran++ ))
    for row in ${(f)JXA_OUT}; do
      f=("${(@ps:$US:)row}")
      add_item global-package pip PyPI "$f[1]" "" "$f[2]" "" "" "$py" not-checked ""
    done
  done
  local note="interpreters listed: $ran"
  (( nopip )) && note+="; without pip or failed: $nopip"
  (( skipped )) && note+="; virtual environments or user folders skipped: $skipped"
  if (( ran )); then set_source pip ok "$note"
  elif (( nopip )); then set_source pip error "$note"
  else set_source pip missing "$note"; fi
}

collect_gem() {
  progress "gem"
  need_cmd gem gem || return
  local g=$REPLY line v
  clt_ok $g || { set_source gem missing ""; return; }
  run $g list --local
  if (( RC != 0 )); then fail_note; set_source gem error "$REPLY"; return; fi
  for line in ${(f)CMD_OUT}; do
    [[ $line =~ '^([^ ]+) \((.+)\)$' ]] || continue
    local name=$match[1]
    for v in ${(s:, :)match[2]}; do
      v=${v#default: }
      add_item global-package gem RubyGems "$name" "" "${v%% *}" "" "" "" not-checked ""
    done
  done
  set_source gem ok ""
}

collect_cargo() {
  progress "cargo"
  need_cmd cargo cargo $HOME_DIR/.cargo/bin/cargo || return
  local line
  run $REPLY install --list
  if (( RC != 0 )); then fail_note; set_source cargo error "$REPLY"; return; fi
  for line in ${(f)CMD_OUT}; do
    [[ $line =~ '^([^[:space:]]+) v([^[:space:]:]+)( \((.*)\))?:$' ]] || continue
    if [[ -z $match[4] ]]; then
      add_item global-package cargo crates.io "$match[1]" "" "$match[2]" "" "" "" not-checked ""
    elif [[ $match[4] == /* ]]; then
      add_linked cargo "$match[1]" "$match[2]" "$match[4]"
    else
      # Installed from a git or other source: not a crates.io package; the source URL is not kept.
      add_item global-package cargo "" "$match[1]" "" "$match[2]" "" "" "" not-checked ""
    fi
  done
  set_source cargo ok ""
}

# collect_editor <source> <command> <bundle-relative CLI path>
collect_editor() {
  local src=$1 cmd=$2 rel=$3 cli="" line
  progress "editor extensions: $src"
  local p
  # Prefer the editor's own bundle CLI: a "code" on PATH may belong to another editor.
  for p in /Applications/$rel $HOME_DIR/Applications/$rel; do
    [[ -x $p ]] && ! is_protected $p && { cli=$p; break }
  done
  if [[ -z $cli ]]; then
    need_cmd $src $cmd || return
    cli=$REPLY
    if [[ $src == vscode && ${cli:A} == */(Cursor|Windsurf).app/* ]]; then
      set_source $src missing ""
      return
    fi
  fi
  run $cli --list-extensions --show-versions
  if (( RC != 0 )); then fail_note; set_source $src error "$REPLY"; return; fi
  for line in ${(f)CMD_OUT}; do
    [[ $line =~ '^([^@[:space:]]+)@([^@[:space:]]+)$' ]] && add_item editor-extension $src "" "$match[1]" "$match[1]" "$match[2]" "" "${match[1]%%.*}" "" not-checked ""
  done
  set_source $src ok ""
}

collect_launchd() {
  progress "launch agents and daemons"
  local dir plist label prog failed=0
  for dir in /Library/LaunchAgents /Library/LaunchDaemons $HOME_DIR/Library/LaunchAgents; do
    [[ -d $dir ]] || continue
    for plist in $dir/*.plist(N); do
      plist_get $plist Label; label=$REPLY
      if (( RC != 0 )) && [[ ! -r $plist ]]; then (( failed++ )); continue; fi
      plist_get $plist Program; prog=$REPLY
      [[ -z $prog ]] && { plist_get $plist ProgramArguments:0; prog=$REPLY }
      sig_check "$prog"
      mask_path $plist
      add_item autostart launchd "" "${label:-${${plist:t}%.plist}}" "$REPLY" "" "" "" "$prog" "$SIG_STATUS" "$SIG_SIGNER"
    done
  done
  if (( failed )); then set_source launchd ok "unreadable files: $failed"
  else set_source launchd ok ""; fi
}

collect_sysext() {
  progress "system extensions"
  if [[ ! -x /usr/bin/systemextensionsctl ]]; then set_source systemextensionsctl missing ""; return; fi
  run /usr/bin/systemextensionsctl list
  if (( RC != 0 )); then fail_note; set_source systemextensionsctl error "$REPLY"; return; fi
  local line bid ver
  local -a f
  for line in ${(f)CMD_OUT}; do
    f=("${(@ps:\t:)line}")
    (( $#f >= 6 )) || continue
    [[ $f[4] =~ '^(.+) \(([^)]*)\)$' ]] || continue
    bid=$match[1] ver=${match[2]%%/*}
    add_item system-extension systemextensionsctl "" "$f[5]" "$bid" "$ver" "" "$f[3]" "" not-checked ""
  done
  set_source systemextensionsctl ok ""
}

# ================================================================= main
COLLECTED_AT=$(strftime '%Y-%m-%dT%H:%M:%S%z' $EPOCHSECONDS)
COLLECTED_AT="${COLLECTED_AT[1,-3]}:${COLLECTED_AT[-2,-1]}"
run /usr/bin/sw_vers -productVersion; OS_VERSION=${CMD_OUT//[[:space:]]/}
run /usr/bin/sw_vers -buildVersion;   OS_BUILD=${CMD_OUT//[[:space:]]/}
run /usr/bin/uname -m;                OS_ARCH=${CMD_OUT//[[:space:]]/}

collect_apps
collect_brew
collect_mas
collect_path_runtimes
collect_dotnet
collect_java
collect_uv_python
collect_version_managers
collect_npm
collect_pnpm
collect_yarn
collect_bun
collect_uv_tool
collect_pipx
collect_pip
collect_gem
collect_cargo
collect_editor vscode code "Visual Studio Code.app/Contents/Resources/app/bin/code"
collect_editor cursor cursor "Cursor.app/Contents/Resources/app/bin/cursor"
collect_editor windsurf windsurf "Windsurf.app/Contents/Resources/app/bin/windsurf"
collect_launchd
collect_sysext

progress "writing snapshot"
typeset -a SRC_LINES
for s in $SRC_ORDER; do
  SRC_LINES+=("S$US$s$US${SRC_STATUS[$s]}$US${SRC_COUNT[$s]:-0}$US${SRC_NOTE[$s]}")
done
JSON=$(print -rl -- $SRC_LINES $ITEMS | /usr/bin/osascript -l JavaScript -e "$JXA_SRC" assemble \
  "$COLLECTOR_NAME" "$COLLECTOR_VERSION" "$COLLECTED_AT" "$MACHINE_ALIAS" \
  "$OS_VERSION" "$OS_BUILD" "$OS_ARCH" "$HOME_DIR" "$HOME_REAL" "$UID_NUM" 2>/dev/null)
if [[ $? -ne 0 || $JSON != '{'* ]]; then
  print -u2 "collect-macos: could not build the snapshot JSON"
  exit 1
fi
if ! print -r -- "$JSON" > $OUTPUT_FILE; then
  print -u2 "collect-macos: could not write the output file"
  exit 1
fi
progress "done: ${#ITEMS} items from ${#SRC_ORDER} sources"
exit 0
