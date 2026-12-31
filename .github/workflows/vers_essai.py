"""Fichiers publics de la phase d'essai, tirés des fichiers de production (publics/*.yml) : aucune programmation horaire
(lancés à la main seulement), mode essai forcé (ESSAI "1" : écritures dans les branches « -essai » du coffre), choix « essai »
retiré ; Secours exclu (il écrirait côté secours) ; Cadence relancée pour l'essai vers « ping.yml » (aucun calcul en double)."""
import os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ICI, "essai")
os.makedirs(OUT, exist_ok=True)
for f in sorted(os.listdir(ICI)):
    if not f.endswith(".yml") or f == "secours.yml":
        continue
    t = open(os.path.join(ICI, f), encoding="utf8").read()
    if f != "cadence.yml":
        t = re.sub(r"  schedule:\n(    - cron: .*\n)+", "", t)
        t = re.sub(r"      essai:\n        type: choice\n        options: \[\"0\", \"1\"\]\n        default: \"0\"\n", "", t)
        t = t.replace("ESSAI: ${{ github.event_name == 'workflow_dispatch' && inputs.essai || '0' }}", 'ESSAI: "1"')
        t = t.replace("  workflow_dispatch:\n    inputs:\n\n", "  workflow_dispatch: {}\n\n")
        if f == "maj.yml":
            # essai de la base du soir (lancée à la main, au même moment que celle de production, pour comparer) : le choix « soir »
            # existe en production depuis le 24/10/2026 (rattrapage de Cadence) ; sans programmation, seule l'entrée compte
            n = t.count("SOIR: ${{ (github.event.schedule == '35 22 * * *' || (github.event_name == 'workflow_dispatch' && inputs.soir == '1')) && '1' || '0' }}")
            assert n == 2, n
            t = t.replace("SOIR: ${{ (github.event.schedule == '35 22 * * *' || (github.event_name == 'workflow_dispatch' && inputs.soir == '1')) && '1' || '0' }}", "SOIR: ${{ inputs.soir || '0' }}")
    else:
        # essai : le rattrapage ne relance rien (les tâches d'essai n'ont pas de programmation) — ligne de données vidée
        t = re.sub(r"          done <<'EOF'\n(.*?)          EOF\n", "          done <<'EOF'\n          EOF\n", t, flags=re.S)
        assert "Rattrapage" in t and "|maj.yml|" not in t
        t = t.replace("CIBLE: maj.yml", "CIBLE: ping.yml")
        # essai : la boucle ne lance aucune base du soir (Q63, 25/11/2026 : en production, elle la lance à 22 h 35 UTC)
        assert t.count("      BASE: maj.yml\n") == 1
        t = t.replace("      BASE: maj.yml\n", '      BASE: ""\n')
    assert "inputs.essai" not in t and ("  schedule:" not in t or f == "cadence.yml"), f
    open(os.path.join(OUT, f), "w", encoding="utf8").write(t)
open(os.path.join(OUT, "ping.yml"), "w", encoding="utf8").write(
    'name: Ping\n\non:\n  workflow_dispatch:\n    inputs:\n      mode:\n        default: ""\n\npermissions: {}\n\n'
    'jobs:\n  a:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 2\n    steps:\n      - name: Étape 1\n        run: date -u +%H:%M:%S\n')
print(sorted(os.listdir(OUT)))
