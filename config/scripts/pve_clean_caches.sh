#!/usr/bin/env bash

# ==============================================================================
#  PVE (Antigravity Linux) 定时缓存、Cargo 闲置构建与 Zellij 过期会话清理脚本 (v1.0)
#  参考 macOS 版 clean_caches.sh 风格设计：
#  - 仅依赖 bash / find / du / awk / stat，支持 -n/--dry-run 与 -q/--quiet
#  - 绝不触碰 /root/.gemini/antigravity 对话历史、项目源码或运行中进程/会话
# ==============================================================================

set -u

export PATH="/root/.local/bin:/root/.cargo/bin:/usr/local/go/bin:/usr/local/share/mise/shims:/root/.local/share/mise/shims:/usr/local/bin:/usr/bin:/bin:$PATH"
export HOME="${HOME:-/root}"

# 默认参数
DRY_RUN=0
DAYS=7
ZELLIJ_DAYS=14
CARGO_DAYS=14
INCLUDE_RUNTIMES=0
AGGRESSIVE=0
QUIET=0
PROJECTS_ROOT="${PVE_PROJECTS_ROOT:-/root/Projects}"

usage() {
    cat <<EOF
用法: $(basename "$0") [选项]

选项:
  -n, --dry-run          演习模式，仅统计可清理空间与待删会话，不执行删除
      --days N           日志 / mise 下载缓存 / 损坏备份的保留天数 (默认: 7)
      --zellij-days N    Zellij (EXITED) 僵尸会话保留天数 (默认: 14; 0 表示清理全部已退出会话)
      --cargo-days N     Rust target/{debug,release} 闲置清理天数 (默认: 14; -1 表示跳过 Cargo)
      --runtimes         额外清理可重下的无头浏览器运行时缓存 (/root/.cache/puppeteer 等)
      --all              等价于启用 --runtimes
      --aggressive       深度模式：uv cache clean、go clean -modcache、清空全部 mise downloads-cas
  -q, --quiet            静默模式，仅输出最终汇总行
  -h, --help             显示帮助信息
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        -n|--dry-run)
            DRY_RUN=1
            shift
            ;;
        --days)
            [ $# -ge 2 ] && echo "$2" | grep -Eq '^[0-9]+$' || { echo "错误: --days 需要非负整数" >&2; exit 1; }
            DAYS="$2"
            shift 2
            ;;
        --zellij-days)
            [ $# -ge 2 ] && echo "$2" | grep -Eq '^[0-9]+$' || { echo "错误: --zellij-days 需要非负整数" >&2; exit 1; }
            ZELLIJ_DAYS="$2"
            shift 2
            ;;
        --cargo-days)
            [ $# -ge 2 ] && echo "$2" | grep -Eq '^-?[0-9]+$' || { echo "错误: --cargo-days 需要整数" >&2; exit 1; }
            CARGO_DAYS="$2"
            shift 2
            ;;
        --runtimes|--all)
            INCLUDE_RUNTIMES=1
            shift
            ;;
        --aggressive)
            AGGRESSIVE=1
            shift
            ;;
        -q|--quiet)
            QUIET=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "未知参数: $1" >&2
            usage >&2
            exit 1
            ;;
    esac
done

TOTAL_CLI_OBSERVED_KB=0
TOTAL_CLI_FREED_KB=0
TOTAL_DIR_OBSERVED_KB=0
TOTAL_DIR_FREED_KB=0
ZELLIJ_CANDIDATES=0
ZELLIJ_DELETED=0

format_kb() {
    awk -v kb="${1:-0}" 'BEGIN {
        if (kb <= 0) { printf "0 B"; exit }
        if (kb < 1024) { printf "%d KiB", kb; exit }
        mb = kb / 1024.0
        if (mb < 1024) { printf "%.1f MiB", mb; exit }
        gb = mb / 1024.0
        printf "%.2f GiB", gb
    }'
}

dir_kb() {
    local target="$1"
    [ -e "$target" ] || { echo 0; return; }
    du -sk "$target" 2>/dev/null | awk 'NR==1 {print $1+0} END {if (NR==0) print 0}'
}

sum_paths_kb() {
    local total=0 p
    for p in "$@"; do
        total=$((total + $(dir_kb "$p")))
    done
    echo "$total"
}

log_line() {
    [ "$QUIET" -eq 0 ] && printf "%s\n" "$1"
}

clean_dir_all() {
    local label="$1"
    local target="$2"
    [ -d "$target" ] || return 0

    local before_kb
    before_kb=$(dir_kb "$target")
    [ "$before_kb" -gt 0 ] || return 0

    TOTAL_DIR_OBSERVED_KB=$((TOTAL_DIR_OBSERVED_KB + before_kb))

    if [ "$DRY_RUN" -eq 1 ]; then
        log_line "$(printf "  [DRY-RUN] %-36s %10s  (%s)" "$label" "$(format_kb "$before_kb")" "$target")"
        return 0
    fi

    find "$target" -mindepth 1 -maxdepth 1 -exec rm -rf {} + 2>/dev/null || true

    local after_kb freed_kb
    after_kb=$(dir_kb "$target")
    freed_kb=$((before_kb - after_kb))
    [ "$freed_kb" -lt 0 ] && freed_kb=0
    TOTAL_DIR_FREED_KB=$((TOTAL_DIR_FREED_KB + freed_kb))

    log_line "$(printf "  [CLEANED] %-36s %10s  (%s)" "$label" "$(format_kb "$freed_kb")" "$target")"
}

clean_dir_older() {
    local label="$1"
    local target="$2"
    local age_days="$3"
    [ -d "$target" ] || return 0

    if [ "$age_days" -le 0 ]; then
        clean_dir_all "$label" "$target"
        return 0
    fi

    local before_kb reclaim_kb
    before_kb=$(dir_kb "$target")
    [ "$before_kb" -gt 0 ] || return 0

    reclaim_kb=$(find "$target" -type f -mtime "+${age_days}" -exec stat -c "%b" {} + 2>/dev/null | awk '{sum += $1} END {printf "%d", (sum * 512 + 1023) / 1024}')
    [ "${reclaim_kb:-0}" -gt 0 ] || return 0

    TOTAL_DIR_OBSERVED_KB=$((TOTAL_DIR_OBSERVED_KB + reclaim_kb))

    if [ "$DRY_RUN" -eq 1 ]; then
        log_line "$(printf "  [DRY-RUN] %-36s %10s  (>%dd in %s)" "$label" "$(format_kb "$reclaim_kb")" "$age_days" "$target")"
        return 0
    fi

    find "$target" -type f -mtime "+${age_days}" -delete 2>/dev/null || true
    find "$target" -mindepth 1 -type d -empty -delete 2>/dev/null || true

    local after_kb freed_kb
    after_kb=$(dir_kb "$target")
    freed_kb=$((before_kb - after_kb))
    [ "$freed_kb" -lt 0 ] && freed_kb=0
    TOTAL_DIR_FREED_KB=$((TOTAL_DIR_FREED_KB + freed_kb))

    if [ "$freed_kb" -gt 0 ]; then
        log_line "$(printf "  [CLEANED] %-36s %10s  (>%dd in %s)" "$label" "$(format_kb "$freed_kb")" "$age_days" "$target")"
    fi
}

clean_entries_older() {
    local label="$1"
    local target="$2"
    local age_days="$3"
    [ -d "$target" ] || return 0

    if [ "$age_days" -le 0 ]; then
        clean_dir_all "$label" "$target"
        return 0
    fi

    local entries=() entry
    while IFS= read -r -d '' entry; do
        entries+=("$entry")
    done < <(find "$target" -mindepth 1 -maxdepth 1 -mtime "+${age_days}" -print0 2>/dev/null)

    [ "${#entries[@]}" -gt 0 ] || return 0

    local before_kb reclaim_kb
    before_kb=$(dir_kb "$target")
    reclaim_kb=$(sum_paths_kb "${entries[@]}")
    [ "${reclaim_kb:-0}" -gt 0 ] || return 0

    TOTAL_DIR_OBSERVED_KB=$((TOTAL_DIR_OBSERVED_KB + reclaim_kb))

    if [ "$DRY_RUN" -eq 1 ]; then
        log_line "$(printf "  [DRY-RUN] %-36s %10s  (>%dd in %s)" "$label" "$(format_kb "$reclaim_kb")" "$age_days" "$target")"
        return 0
    fi

    rm -rf "${entries[@]}" 2>/dev/null || true

    local after_kb freed_kb
    after_kb=$(dir_kb "$target")
    freed_kb=$((before_kb - after_kb))
    [ "$freed_kb" -lt 0 ] && freed_kb=0
    TOTAL_DIR_FREED_KB=$((TOTAL_DIR_FREED_KB + freed_kb))

    if [ "$freed_kb" -gt 0 ]; then
        log_line "$(printf "  [CLEANED] %-36s %10s  (>%dd in %s)" "$label" "$(format_kb "$freed_kb")" "$age_days" "$target")"
    fi
}

run_cli_cleaner() {
    local label="$1"
    local bin="$2"
    local watch_spec="$3"
    local note="$4"
    shift 4

    local bin_path
    bin_path=$(command -v "$bin" 2>/dev/null || true)
    [ -n "$bin_path" ] || return 0

    local old_ifs="$IFS"
    IFS='|'
    # shellcheck disable=SC2086
    set -- $watch_spec "$@"
    IFS="$old_ifs"

    local watch_paths=() cmd_args=() in_cmd=0 arg
    for arg in "$@"; do
        if [ "$arg" = "--" ]; then
            in_cmd=1
            continue
        fi
        if [ "$in_cmd" -eq 0 ]; then
            watch_paths+=("$arg")
        else
            cmd_args+=("$arg")
        fi
    done

    local before_kb
    before_kb=$(sum_paths_kb "${watch_paths[@]}")
    [ "$before_kb" -gt 0 ] || return 0

    TOTAL_CLI_OBSERVED_KB=$((TOTAL_CLI_OBSERVED_KB + before_kb))

    if [ "$DRY_RUN" -eq 1 ]; then
        log_line "$(printf "  [DRY-RUN] %-36s %10s  (%s)" "$label" "$(format_kb "$before_kb")" "$note")"
        return 0
    fi

    "$bin_path" "${cmd_args[@]}" >/dev/null 2>&1 || true

    local after_kb freed_kb
    after_kb=$(sum_paths_kb "${watch_paths[@]}")
    freed_kb=$((before_kb - after_kb))
    [ "$freed_kb" -lt 0 ] && freed_kb=0
    TOTAL_CLI_FREED_KB=$((TOTAL_CLI_FREED_KB + freed_kb))

    log_line "$(printf "  [CLEANED] %-36s %10s  (before: %s, after: %s)" "$label" "$(format_kb "$freed_kb")" "$(format_kb "$before_kb")" "$(format_kb "$after_kb")")"
}

clean_idle_cargo_targets() {
    [ "$CARGO_DAYS" -ge 0 ] || return 0
    [ -d "$PROJECTS_ROOT" ] || return 0

    # 若存在正在运行的 Rust 编译或 Descartes 任务，跳过以避免打断构建
    if pgrep -x 'cargo' >/dev/null 2>&1 || pgrep -x 'rustc' >/dev/null 2>&1 || pgrep -f 'descartes_watchdog' >/dev/null 2>&1; then
        log_line "  [SKIPPED] Cargo idle target cleanup          (active cargo/rustc/descartes process detected)"
        return 0
    fi

    local manifest
    while IFS= read -r -d '' manifest; do
        local proj_dir proj_name target_dir
        proj_dir=$(dirname "$manifest")
        proj_name=$(basename "$proj_dir")
        target_dir="$proj_dir/target"
        [ -d "$target_dir" ] || continue

        local sub
        for sub in debug release tmp; do
            local sub_path="$target_dir/$sub"
            [ -d "$sub_path" ] || continue

            # 仅当该编译子目录在 CARGO_DAYS 天内无任何文件改动时才清理（保留 target/*_report.* 等基准报告）
            if [ "$CARGO_DAYS" -gt 0 ]; then
                local recent_file
                recent_file=$(find "$sub_path" -mtime "-${CARGO_DAYS}" -print -quit 2>/dev/null || true)
                if [ -n "$recent_file" ]; then
                    continue
                fi
            fi

            local before_kb
            before_kb=$(dir_kb "$sub_path")
            [ "$before_kb" -gt 0 ] || continue

            TOTAL_DIR_OBSERVED_KB=$((TOTAL_DIR_OBSERVED_KB + before_kb))

            if [ "$DRY_RUN" -eq 1 ]; then
                log_line "$(printf "  [DRY-RUN] %-36s %10s  (idle >%dd: %s)" "Cargo $proj_name/target/$sub" "$(format_kb "$before_kb")" "$CARGO_DAYS" "$sub_path")"
            else
                rm -rf "$sub_path" 2>/dev/null || true
                local after_kb freed_kb
                after_kb=$(dir_kb "$sub_path")
                freed_kb=$((before_kb - after_kb))
                [ "$freed_kb" -lt 0 ] && freed_kb=0
                TOTAL_DIR_FREED_KB=$((TOTAL_DIR_FREED_KB + freed_kb))
                log_line "$(printf "  [CLEANED] %-36s %10s  (idle >%dd: %s)" "Cargo $proj_name/target/$sub" "$(format_kb "$freed_kb")" "$CARGO_DAYS" "$sub_path")"
            fi
        done
    done < <(find "$PROJECTS_ROOT" -maxdepth 3 -name "Cargo.toml" -not -path "*/target/*" -not -path "*/.git/*" -print0 2>/dev/null)
}

clean_expired_zellij_sessions() {
    local z_bin
    z_bin=$(command -v zellij 2>/dev/null || true)
    [ -n "$z_bin" ] || return 0

    local raw_list
    raw_list=$("$z_bin" list-sessions --no-formatting 2>/dev/null || true)
    [ -n "$raw_list" ] || return 0

    local line sess age_days
    while IFS= read -r line; do
        # 严格只处理已退出的 EXITED 会话，绝不触碰活跃会话
        case "$line" in
            *"(EXITED"*) ;;
            *) continue ;;
        esac

        sess=$(printf "%s\n" "$line" | sed -E 's/[[:space:]]+\[Created .*$//')
        [ -n "$sess" ] || continue

        age_days=$(printf "%s\n" "$line" | awk '
            {
                if (!match($0, /\[Created [^]]+ ago\]/)) { print -1; exit }
                s = substr($0, RSTART, RLENGTH)
                days = 0
                n = split(s, tok, /[[:space:]]+/)
                for (i = 1; i <= n; i++) {
                    if (tok[i] ~ /^[0-9]+years?$/)  { gsub(/[^0-9]/, "", tok[i]); days += tok[i] * 365 }
                    else if (tok[i] ~ /^[0-9]+months?$/) { gsub(/[^0-9]/, "", tok[i]); days += tok[i] * 30 }
                    else if (tok[i] ~ /^[0-9]+weeks?$/)  { gsub(/[^0-9]/, "", tok[i]); days += tok[i] * 7 }
                    else if (tok[i] ~ /^[0-9]+days?$/)   { gsub(/[^0-9]/, "", tok[i]); days += tok[i] }
                    else if (tok[i] ~ /^[0-9]+h$/)       { gsub(/[^0-9]/, "", tok[i]); days += tok[i] / 24.0 }
                }
                printf "%.2f", days
            }')

        local expired
        expired=$(awk -v a="$age_days" -v thr="$ZELLIJ_DAYS" 'BEGIN { print (a >= 0 && a >= thr) ? 1 : 0 }')
        [ "$expired" -eq 1 ] || continue

        ZELLIJ_CANDIDATES=$((ZELLIJ_CANDIDATES + 1))
        if [ "$DRY_RUN" -eq 1 ]; then
            log_line "$(printf "  [DRY-RUN] %-36s %10s  (%s)" "Zellij EXITED session" "${age_days}d" "$sess")"
        else
            if "$z_bin" delete-session "$sess" >/dev/null 2>&1; then
                ZELLIJ_DELETED=$((ZELLIJ_DELETED + 1))
                log_line "$(printf "  [CLEANED] %-36s %10s  (%s)" "Zellij EXITED session" "${age_days}d" "$sess")"
            fi
        fi
    done <<< "$raw_list"
}

MODE_LABEL="EXECUTE"
[ "$DRY_RUN" -eq 1 ] && MODE_LABEL="DRY-RUN"
log_line "=== PVE Cache & Session Cleaner [$MODE_LABEL] $(date '+%Y-%m-%d %H:%M:%S %Z') ==="

# 1. CLI 原生安全缓存剪枝
if [ "$AGGRESSIVE" -eq 1 ]; then
    run_cli_cleaner "uv cache (clean)" "uv" "$HOME/.cache/uv" "uv cache clean" -- cache clean
else
    run_cli_cleaner "uv cache (prune)" "uv" "$HOME/.cache/uv" "uv cache prune" -- cache prune
fi

run_cli_cleaner "npm cache" "npm" "$HOME/.npm/_cacache" "npm cache clean --force" -- cache clean --force
run_cli_cleaner "pip cache" "pip3" "$HOME/.cache/pip" "pip3 cache purge" -- cache purge
run_cli_cleaner "Go build cache" "go" "$HOME/.cache/go-build" "go clean -cache" -- clean -cache
run_cli_cleaner "APT archives cache" "apt-get" "/var/cache/apt/archives" "apt-get clean" -- clean

if [ "$AGGRESSIVE" -eq 1 ]; then
    run_cli_cleaner "Go module cache" "go" "$HOME/go/pkg/mod" "go clean -modcache" -- clean -modcache
fi

# 2. 可再生目录与过期日志缓存
clean_entries_older "npm _npx temp packages" "$HOME/.npm/_npx" "$DAYS"
clean_dir_older "npm _logs" "$HOME/.npm/_logs" "$DAYS"

if [ "$AGGRESSIVE" -eq 1 ]; then
    clean_dir_all "mise downloads-cas" "$HOME/.cache/mise/downloads-cas"
else
    clean_dir_older "mise downloads-cas" "$HOME/.cache/mise/downloads-cas" "$DAYS"
fi

# 3. 损坏的 SQLite 备份文件（不影响 conversations/ 或 brain/ 主历史）
if [ -f "$HOME/.gemini/antigravity/conversation_summaries.db.corrupted_bak" ]; then
    corrupt_path="$HOME/.gemini/antigravity/conversation_summaries.db.corrupted_bak"
    corrupt_kb=$(dir_kb "$corrupt_path")
    if [ "$corrupt_kb" -gt 0 ]; then
        TOTAL_DIR_OBSERVED_KB=$((TOTAL_DIR_OBSERVED_KB + corrupt_kb))
        if [ "$DRY_RUN" -eq 1 ]; then
            log_line "$(printf "  [DRY-RUN] %-36s %10s  (%s)" "Antigravity corrupted_bak" "$(format_kb "$corrupt_kb")" "$corrupt_path")"
        else
            rm -f "$corrupt_path" 2>/dev/null || true
            TOTAL_DIR_FREED_KB=$((TOTAL_DIR_FREED_KB + corrupt_kb))
            log_line "$(printf "  [CLEANED] %-36s %10s  (%s)" "Antigravity corrupted_bak" "$(format_kb "$corrupt_kb")" "$corrupt_path")"
        fi
    fi
fi

# 4. 可选：无头浏览器运行时缓存
if [ "$INCLUDE_RUNTIMES" -eq 1 ]; then
    clean_dir_all "Puppeteer browsers" "$HOME/.cache/puppeteer"
    clean_dir_all "Playwright browsers" "$HOME/.cache/ms-playwright"
fi

# 5. Cargo 闲置构建目录清理 (仅清理超过 CARGO_DAYS 天未修改的 target/{debug,release,tmp})
clean_idle_cargo_targets

# 6. Zellij 超期 EXITED 会话清理 (默认保留 ZELLIJ_DAYS=14 天内可复活会话)
clean_expired_zellij_sessions

# 7. 汇总输出
if [ "$DRY_RUN" -eq 1 ]; then
    printf "[SUMMARY] Dry-run only: directory/target candidates = %s, CLI cache pools = %s, expired Zellij sessions (>=%dd) = %d.\n" \
        "$(format_kb "$TOTAL_DIR_OBSERVED_KB")" "$(format_kb "$TOTAL_CLI_OBSERVED_KB")" "$ZELLIJ_DAYS" "$ZELLIJ_CANDIDATES"
else
    TOTAL_FREED_KB=$((TOTAL_CLI_FREED_KB + TOTAL_DIR_FREED_KB))
    printf "[SUMMARY] Freed %s (CLI pruners: %s, dirs/Cargo: %s); deleted %d expired Zellij session(s) (>=%dd).\n" \
        "$(format_kb "$TOTAL_FREED_KB")" "$(format_kb "$TOTAL_CLI_FREED_KB")" "$(format_kb "$TOTAL_DIR_FREED_KB")" "$ZELLIJ_DELETED" "$ZELLIJ_DAYS"
fi
