#!/usr/bin/env python3
"""
Effets d'optique dans le terminal — style GitHub ASCII demos.

Effets inclus :
  1. Donut 3D qui tourne (portage du celebre donut.c de a1k0n)
  2. Plasma psychedelique
  3. Pluie Matrix
  4. Feu

Usage :
    python3 effets_terminal.py            # menu interactif
    python3 effets_terminal.py donut      # lance un effet directement
    python3 effets_terminal.py plasma 60  # effet pendant 60 secondes

Quitte un effet avec Ctrl+C (retour au menu).
"""

import math
import os
import shutil
import signal
import sys
import time
import random

RESET = "\x1b[0m"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"
ALT_SCREEN_ON = "\x1b[?1049h"
ALT_SCREEN_OFF = "\x1b[?1049l"


def terminal_size():
    cols, rows = shutil.get_terminal_size((80, 24))
    return cols, rows - 1


class InterruptionSilencieuse:
    """Capture Ctrl+C pour revenir au menu proprement."""

    def __enter__(self):
        self.old = signal.getsignal(signal.SIGINT)
        signal.signal(signal.SIGINT, self._handler)
        return self

    def _handler(self, *_):
        raise KeyboardInterrupt

    def __exit__(self, *exc):
        signal.signal(signal.SIGINT, self.old)
        return False


def ecran_efface():
    sys.stdout.write("\x1b[2J\x1b[H" + HIDE_CURSOR)
    sys.stdout.flush()


def ecran_restore():
    sys.stdout.write(RESET + SHOW_CURSOR + "\x1b[0m")
    sys.stdout.flush()


# ----------------------------------------------------------------------
# 1. DONUT 3D — portage Python du fameux donut.c (a1k0n)
#    https://www.a1k0n.net/2011/07/20/donut-math.html
# ----------------------------------------------------------------------

CHARS_DONUT = ".,-~:;=!*#$@"


def donut(duree=None):
    cols, rows = terminal_size()
    largeur = min(cols, 90)
    hauteur = min(rows, 40)
    K1 = largeur * 0.4 * 1.5
    A = B = 0.0
    debut = time.time()
    sys.stdout.write("\x1b[2J" + HIDE_CURSOR)
    while duree is None or time.time() - debut < duree:
        zbuffer = [0.0] * (largeur * hauteur)
        sortie = [" "] * (largeur * hauteur)
        for j in range(0, 628, 7):
            theta = j / 100
            ct, st = math.cos(theta), math.sin(theta)
            for i in range(0, 628, 2):
                phi = i / 100
                sp, cp = math.sin(phi), math.cos(phi)
                h = ct + 2
                D = 1 / (sp * h * math.sin(A) + st * math.cos(A) + 5)
                t = sp * h * math.cos(A) - st * math.sin(A)
                x = int(largeur / 2 + K1 * D * (cp * h * math.cos(B) - t * math.sin(B)))
                y = int(hauteur / 2 + K1 * 0.5 * D * (cp * h * math.sin(B) + t * math.cos(B)))
                o = x + largeur * y
                if 0 <= y < hauteur and 0 <= x < largeur and D > zbuffer[o]:
                    zbuffer[o] = D
                    L = int(
                        8
                        * (
                            (st * math.sin(A) - sp * ct * math.cos(A)) * math.cos(B)
                            - sp * ct * math.sin(A)
                            - st * math.cos(A)
                            - cp * ct * math.sin(B)
                        )
                    )
                    sortie[o] = CHARS_DONUT[L if 0 <= L < len(CHARS_DONUT) else 0]
        cadre = "\x1b[H" + "".join(
            "".join(sortie[r * largeur : (r + 1) * largeur]) + "\n"
            for r in range(hauteur)
        )
        sys.stdout.write(cadre)
        sys.stdout.flush()
        A += 0.04
        B += 0.02
        time.sleep(0.03)


# ----------------------------------------------------------------------
# 2. PLASMA — ondes de sinus superposees, couleurs vraies ANSI
# ----------------------------------------------------------------------

PALETTE_PLASMA = [(0, 0, 0), (25, 7, 26), (75, 0, 107), (137, 0, 166),
                  (200, 20, 160), (255, 90, 120), (255, 180, 100), (255, 255, 220)]


def couleur_plasma(v):
    v = max(0.0, min(0.999, v))
    idx = v * (len(PALETTE_PLASMA) - 1)
    i = int(idx)
    f = idx - i
    c1, c2 = PALETTE_PLASMA[i], PALETTE_PLASMA[i + 1]
    return tuple(int(a + (b - a) * f) for a, b in zip(c1, c2))


def plasma(duree=None):
    cols, rows = terminal_size()
    debut = time.time()
    sys.stdout.write(ALT_SCREEN_ON + HIDE_CURSOR)
    t = 0.0
    while duree is None or time.time() - debut < duree:
        lignes = []
        for y in range(rows):
            morceaux = []
            for x in range(cols):
                v = (
                    math.sin(x / 9.0 + t)
                    + math.sin((y / 7.0 + t) * 1.3)
                    + math.sin((x + y) / 11.0 + t * 1.7)
                    + math.sin(math.hypot(x - cols / 2, y - rows / 2) / 6.0 - t * 2.0)
                )
                v = (v + 4) / 8
                r, g, b = couleur_plasma(v)
                morceaux.append("\x1b[48;2;%d;%d;%dm " % (r, g, b))
            lignes.append("".join(morceaux))
        sys.stdout.write("\x1b[H" + "\n".join(lignes) + RESET)
        sys.stdout.flush()
        t += 0.15
        time.sleep(0.04)


# ----------------------------------------------------------------------
# 3. PLUIE MATRIX — colonnes de caracteres qui tombent
# ----------------------------------------------------------------------

KATAKANA = "ﾊﾐﾋｰｳｼﾅﾓﾆｻﾜﾂｵﾘｱﾎﾃ0123456789"


def matrix(duree=None):
    cols, rows = terminal_size()
    sys.stdout.write(ALT_SCREEN_ON + "\x1b[2J" + HIDE_CURSOR)
    gouttes = [random.randint(-rows, 0) for _ in range(cols)]
    longueurs = [random.randint(6, rows // 2 + 8) for _ in range(cols)]
    vitesses = [random.uniform(0.5, 1.5) for _ in range(cols)]
    debut = time.time()
    last = 0.0
    while duree is None or time.time() - debut < duree:
        maintenant = time.time()
        if maintenant - last < 0.06:
            time.sleep(0.01)
            continue
        last = maintenant
        sys.stdout.write("\x1b[H")
        for y in range(rows):
            ligne = []
            for x in range(cols):
                tete = gouttes[x]
                dist = tete - y
                if 0 <= dist < longueurs[x]:
                    if dist == 0:
                        ligne.append("\x1b[1;97m%s" % random.choice(KATAKANA))
                    elif dist < longueurs[x] * 0.3:
                        ligne.append("\x1b[38;5;82m%s" % random.choice(KATAKANA))
                    else:
                        ligne.append("\x1b[38;5;22m%s" % random.choice(KATAKANA))
                else:
                    ligne.append(" ")
            sys.stdout.write("".join(ligne) + "\n")
        sys.stdout.write(RESET)
        sys.stdout.flush()
        for x in range(cols):
            gouttes[x] += vitesses[x]
            if gouttes[x] - longueurs[x] > rows:
                gouttes[x] = random.randint(-rows // 2, 0)
                longueurs[x] = random.randint(6, rows // 2 + 8)
                vitesses[x] = random.uniform(0.5, 1.5)


# ----------------------------------------------------------------------
# 4. FEU — effet incendie classique (propagation + palette de chaleur)
# ----------------------------------------------------------------------

PALETTE_FEU = " .:-=+*#%@"


def feu(duree=None):
    cols, rows = terminal_size()
    sys.stdout.write(ALT_SCREEN_ON + HIDE_CURSOR)
    largeur, hauteur = cols, rows
    tampon = [0.0] * (largeur * hauteur)
    for x in range(largeur):
        for y in range(hauteur - 3, hauteur):
            tampon[y * largeur + x] = 1.0
    debut = time.time()
    while duree is None or time.time() - debut < duree:
        for y in range(1, hauteur):
            for x in range(largeur):
                src = y * largeur + x
                dec = random.randint(-1, 1)
                dst = (y - 1) * largeur + min(max(x + dec, 0), largeur - 1)
                tampon[dst] = max(0.0, tampon[src] - random.uniform(0.01, 0.05))
        lignes = []
        for y in range(hauteur):
            ligne = []
            for x in range(largeur):
                v = tampon[y * largeur + x]
                if v <= 0.02:
                    ligne.append(" ")
                else:
                    c = PALETTE_FEU[min(int(v * len(PALETTE_FEU)), len(PALETTE_FEU) - 1)]
                    ligne.append("\x1b[38;5;%dm%s" % (min(196 + int(v * 60), 231), c))
            lignes.append("".join(ligne))
        sys.stdout.write("\x1b[H" + "\n".join(lignes) + RESET)
        sys.stdout.flush()
        time.sleep(0.045)


# ----------------------------------------------------------------------
# Menu
# ----------------------------------------------------------------------

EFFETS = {
    "donut": ("Donut 3D qui tourne", donut),
    "plasma": ("Plasma psychédélique", plasma),
    "matrix": ("Pluie Matrix", matrix),
    "feu": ("Feu", feu),
}


def menu():
    while True:
        ecran_efface()
        cols, _ = terminal_size()
        print("\x1b[1;36m" + "=" * min(46, cols))
        print("   EFFETS D'OPTIQUE DANS LE TERMINAL")
        print("=" * min(46, cols) + RESET)
        for i, (cle, (titre, _)) in enumerate(EFFETS.items(), 1):
            print("  %d. %-24s \x1b[2m(%s)\x1b[0m" % (i, titre, cle))
        print("  q. Quitter")
        try:
            choix = input("\x1b[1mTon choix : \x1b[0m").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        if choix == "q":
            break
        if choix.isdigit() and 1 <= int(choix) <= len(EFFETS):
            cle = list(EFFETS)[int(choix) - 1]
        elif choix in EFFETS:
            cle = choix
        else:
            continue
        try:
            with InterruptionSilencieuse():
                EFFETS[cle][1]()
        except KeyboardInterrupt:
            pass
        finally:
            ecran_restore()
    ecran_restore()
    print("A bientot !")


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    cle = args[0].lower()
    if cle not in EFFETS:
        print("Effets disponibles : %s" % ", ".join(EFFETS))
        sys.exit(1)
    duree = float(args[1]) if len(args) > 1 else None
    try:
        with InterruptionSilencieuse():
            EFFETS[cle][1](duree)
    except KeyboardInterrupt:
        pass
    finally:
        ecran_restore()


if __name__ == "__main__":
    main()
