#!/usr/bin/env bash
# Installe l'équipe d'agents YouTube (plugin « yi ») dans Claude Code et dans Codex, depuis ce dossier,
# puis prépare sur la machine ce que le dérush et le montage demandent (Python du kit, moteur de motion), et pose la
# commande `yi` dans ~/.local/bin.
#
#   bash installer.sh                    tout installer
#   bash installer.sh --plugin-seulement  le plugin et la commande yi, sans le Python du kit ni le moteur de motion
#
# Garde ce dossier là où il est : ton assistant y relit le plugin quand tu le mets à jour.
set -uo pipefail

ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MARCHE="equipe-agents-youtube"
PLUGIN="yi@${MARCHE}"
SEULEMENT_PLUGIN=0
[ "${1:-}" = "--plugin-seulement" ] && SEULEMENT_PLUGIN=1

installe=0

if command -v claude >/dev/null 2>&1; then
  echo "Claude Code trouvé : installation du plugin…"
  claude plugin marketplace remove "$MARCHE" >/dev/null 2>&1 || true
  if claude plugin marketplace add "$ICI" && claude plugin install "$PLUGIN"; then
    echo "  Plugin installé dans Claude Code."
    installe=1
  else
    echo "  L'installation dans Claude Code a échoué : relance la commande, ou écris /plugin dans Claude Code."
  fi
fi

if command -v codex >/dev/null 2>&1; then
  echo "Codex trouvé : installation du plugin…"
  codex plugin marketplace remove "$MARCHE" >/dev/null 2>&1 || true
  if codex plugin marketplace add "$ICI" && codex plugin add "$PLUGIN"; then
    echo "  Plugin installé dans Codex."
    installe=1
  else
    echo "  L'installation dans Codex a échoué : relance la commande, ou suis INSTALLATION.md."
  fi
fi

if [ "$installe" -eq 0 ]; then
  echo "Ni Claude Code ni Codex n'ont été trouvés sur cet ordinateur."
  echo "Installe l'un des deux, puis relance : bash \"$ICI/installer.sh\""
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 est introuvable : installe Python 3.11 ou plus (python.org), puis relance cette commande pour le dérush et le montage."
  exit 1
fi

# La commande `yi` dans ~/.local/bin : un petit lanceur vers ce dossier, que les skills appellent. Un fichier `yi` qui
# n'est pas le nôtre (celui de l'interface complète, par exemple) n'est jamais remplacé.
LANCEUR="$HOME/.local/bin/yi"
MARQUE="équipe d'agents YouTube"
if [ -e "$LANCEUR" ] && ! grep -q "$MARQUE" "$LANCEUR" 2>/dev/null; then
  echo "$LANCEUR existe déjà et n'est pas celui de ce pack : je n'y touche pas (les skills se replient sur bin/yi)."
else
  mkdir -p "$(dirname "$LANCEUR")"
  {
    echo '#!/bin/sh'
    echo "# L'$MARQUE : la commande yi, écrite par installer.sh (relance-le si tu déplaces le dossier du pack)."
    echo "exec python3 \"$ICI/bin/yi\" \"\$@\""
  } >"$LANCEUR.tmp" && chmod 755 "$LANCEUR.tmp" && mv "$LANCEUR.tmp" "$LANCEUR"
  echo "Commande yi : $LANCEUR"
  case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;
    *)
      for fichier in "$HOME/.zshrc" "$HOME/.bashrc"; do
        [ -f "$fichier" ] || [ "$fichier" = "$HOME/.zshrc" ] || continue
        grep -qs '\.local/bin' "$fichier" && continue
        printf '\n# >>> équipe d'"'"'agents YouTube : yi >>>\nexport PATH="$HOME/.local/bin:$PATH"\n# <<< équipe d'"'"'agents YouTube : yi <<<\n' >>"$fichier"
        echo "  Réglé : $fichier (~/.local/bin dans le PATH ; ouvre un nouveau terminal pour qu'il le voie)"
      done
      export PATH="$HOME/.local/bin:$PATH"
      ;;
  esac
fi

if [ "$SEULEMENT_PLUGIN" -eq 0 ]; then
  echo
  echo "Préparation du dérush et du montage (Python du kit, moteur de motion). Ça peut prendre quelques minutes…"
  if ! python3 "$ICI/bin/yi" installer; then
    echo "La préparation n'est pas allée au bout. Les étapes d'écriture marchent déjà ;"
    echo "pour le dérush et le montage, lis le message ci-dessus puis relance : bash \"$ICI/installer.sh\""
  fi
fi

# La transcription du dérush sans Palmier Pro : whisper.cpp sur l'ordinateur, gratuit. Proposé une fois, installé
# seulement si tu dis oui.
if [ "$SEULEMENT_PLUGIN" -eq 0 ] && ! command -v whisper-cli >/dev/null 2>&1 && [ -z "${WHISPER_CLI:-}" ] \
   && command -v brew >/dev/null 2>&1; then
  echo
  if [ -t 0 ]; then
    printf "Installer whisper.cpp avec Homebrew, pour transcrire tes rushes sur ton ordinateur (gratuit) ? [o/N] "
    read -r reponse
    case "$reponse" in
      o|O|oui|Oui|y|Y) brew install whisper-cpp || echo "  whisper.cpp n'a pas pu s'installer : la liste ci-dessous le redira." ;;
    esac
  else
    echo "Pour transcrire tes rushes sur ton ordinateur, gratuitement : brew install whisper-cpp"
  fi
fi

echo
python3 "$ICI/bin/yi" installer --verifier || true
echo
echo "C'est prêt. Ouvre une nouvelle conversation dans ton assistant, dans le dossier de ta chaîne, et écris /yi:demarrer."
