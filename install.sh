#!/usr/bin/env bash
# Instala as skills CDM no Claude Code, Codex e/ou Antigravity (macOS/Linux/Git Bash).
#
# Direto do GitHub, todas as skills em todos os agentes:
#   curl -fsSL https://raw.githubusercontent.com/cdm-contabilidade/cdm-skills/main/install.sh | bash
# Opções (depois de "bash -s --" quando vier pelo curl):
#   --agent claude|codex|antigravity|all   (pode repetir; padrão all)
#   --skill <nome>|all                     (padrão all)
#   --scope user|project                   (padrão user)
#   --project <pasta>                      (padrão: pasta atual; usado com --scope project)
#   --ref <branch>                         (padrão main)
set -euo pipefail

REPO="cdm-contabilidade/cdm-skills"
AGENTS=(); SKILL="all"; SCOPE="user"; PROJECT="$PWD"; REF="main"
while [ $# -gt 0 ]; do
  case "$1" in
    --agent) AGENTS+=("$2"); shift 2 ;;
    --skill) SKILL="$2"; shift 2 ;;
    --scope) SCOPE="$2"; shift 2 ;;
    --project) PROJECT="$2"; shift 2 ;;
    --ref) REF="$2"; shift 2 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) echo "Opção desconhecida: $1" >&2; exit 1 ;;
  esac
done
[ ${#AGENTS[@]} -eq 0 ] && AGENTS=(all)
for a in "${AGENTS[@]}"; do [ "$a" = all ] && AGENTS=(claude codex antigravity) && break; done

# 1. Origem: clone local ou tarball do GitHub.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || echo "")"
if [ -n "$SCRIPT_DIR" ] && [ -d "$SCRIPT_DIR/skills" ]; then
  SRC="$SCRIPT_DIR/skills"
else
  TMP="$(mktemp -d)"
  echo "Baixando $REPO ($REF)..."
  curl -fsSL "https://github.com/$REPO/archive/refs/heads/$REF.tar.gz" | tar -xz -C "$TMP"
  SRC="$(find "$TMP" -mindepth 1 -maxdepth 1 -type d | head -1)/skills"
fi

# 2. Destinos.
dest_for() {
  if [ "$SCOPE" = project ]; then
    case "$1" in claude) echo "$PROJECT/.claude/skills" ;; codex|antigravity) echo "$PROJECT/.agents/skills" ;; esac
  else
    case "$1" in
      claude) echo "$HOME/.claude/skills" ;;
      codex) echo "$HOME/.codex/skills" ;;
      antigravity) echo "$HOME/.gemini/config/skills"; echo "$HOME/.gemini/antigravity/skills" ;;
    esac
  fi
}

# 3. Copia (substitui só as skills deste repositório).
DONE=" "
for a in "${AGENTS[@]}"; do
  while read -r base; do
    [ -z "$base" ] && continue
    case "$DONE" in *" $base "*) continue ;; esac
    DONE="$DONE$base "
    # Caminho legado do Antigravity: só atualiza se já existir (evita a skill aparecer duas vezes).
    case "$base" in */.gemini/antigravity/skills) [ -d "$base" ] || continue ;; esac
    mkdir -p "$base"
    for dir in "$SRC"/*/; do
      name="$(basename "$dir")"
      [ -f "$dir/SKILL.md" ] || continue
      [ "$SKILL" != all ] && [ "$SKILL" != "$name" ] && continue
      rm -rf "${base:?}/$name"
      cp -R "$dir" "$base/$name"
      find "$base/$name" -name __pycache__ -type d -prune -exec rm -rf {} +
      printf '  %-12s %s\n' "$a" "$base/$name"
    done
  done < <(dest_for "$a")
done
echo "Pronto. Reinicie o agente para ele carregar as skills."
