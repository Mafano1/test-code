# Effets d'optique dans le terminal

Recréations en Python pur (aucune dépendance) des effets ASCII/terminal classiques vus sur GitHub.

## Effets inclus

| Effet | Description |
|---|---|
| `donut` | Le célèbre donut 3D qui tourne (portage du [donut.c de a1k0n](https://www.a1k0n.net/2011/07/20/donut-math.html)) |
| `plasma` | Plasma psychédélique en couleurs vraies (ANSI 24 bits) |
| `matrix` | Pluie Matrix avec katakana et traînées vertes |
| `feu` | Feu procédural avec palette de chaleur |

## Utilisation

```bash
# Menu interactif
python3 effets_terminal.py

# Effet spécifique (Ctrl+C pour revenir au menu)
python3 effets_terminal.py donut

# Effet limité dans le temps (secondes)
python3 effets_terminal.py plasma 60
```

Prérequis : Python 3.6+ et un terminal qui gère les séquences ANSI (Linux, macOS, Windows Terminal).
