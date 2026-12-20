"""Enquete : L'interro a fuite (seance 4, biometrie).
Compare la trace relevee sur la cle USB a chaque empreinte suspecte, et si un score depasse
le seuil (0,60), utilise la cle du coupable pour dechiffrer le message Vigenere.

Utilisation :
    python enquete.py trace.png dossier_suspects [--echelle]
Chaque suspect est un fichier image du dossier, nomme avec sa cle : MELEZE.png, CYPRES.png...
Le message chiffre est lu dans message.txt (a creer, a recopier depuis l'enonce).
"""
import os
import re
import sys

import cv2

from cryptobox import vigenere_dechiffrer

SEUIL = 0.60


def score(trace, empreinte):
    """Score du sujet : on tourne la trace de -60 a +60 degres, on prend son centre et on
    le cherche dans l'empreinte (correlation normalisee). Le meilleur score est renvoye."""
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        meilleur = max(meilleur, res.max())
    return float(meilleur)


def localiser(trace, empreinte):
    """Comme score(), mais renvoie aussi l'angle et la zone (x, y, largeur, hauteur), en pixels de
    l'empreinte d'origine, ou le centre de la trace correspond le mieux."""
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur, angle_ok, pos, taille = -1, 0, (0, 0), (0, 0)
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, valeur, _, position = cv2.minMaxLoc(res)
        if valeur > meilleur:
            meilleur, angle_ok, pos = valeur, angle, position
            taille = (centre.shape[1], centre.shape[0])
    zone = (pos[0] * 2, pos[1] * 2, taille[0] * 2, taille[1] * 2)
    return float(meilleur), angle_ok, zone


def annoter(chemin_empreinte, zone, angle, valeur, sortie):
    """Bonus : dessine un rectangle rouge la ou la trace a ete prise sur l'empreinte du coupable."""
    img = cv2.imread(chemin_empreinte)
    x, y, w, h = zone
    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 2)
    img = cv2.copyMakeBorder(img, 0, 46, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    base = img.shape[0] - 46
    cv2.putText(img, "Zone de la trace (rectangle rouge)", (6, base + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1, cv2.LINE_AA)
    cv2.putText(img, "rotation %d deg, score %.3f" % (angle, valeur), (6, base + 36), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1, cv2.LINE_AA)
    cv2.imwrite(sortie, img)


def chemin_suspect(dossier, cle):
    for nom in os.listdir(dossier):
        if os.path.splitext(nom)[0].upper() == cle:
            return os.path.join(dossier, nom)


def ecrire_tableau(resultats, chemin):
    """Ecrit le tableau de tous les scores en Markdown (pour le README)."""
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("| Rang | Suspect | Score | Seuil 0,60 |\n|---|---|---|---|\n")
        for rang, (cle, s) in enumerate(resultats, 1):
            f.write("| %d | %s | %.3f | %s |\n" % (rang, cle, s, "depasse" if s > SEUIL else "non"))


def score_echelles(trace, empreinte, echelles=(0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 1.0)):
    """Variante : meme score, mais la trace est aussi essayee a plusieurs echelles
    (utile si la trace et les empreintes n'ont pas la meme taille, par exemple sur des captures)."""
    return max(score(cv2.resize(trace, None, fx=s, fy=s), empreinte) for s in echelles)


def charger_suspects(dossier):
    """Renvoie {cle: image en niveaux de gris}. La cle est le nom du fichier sans extension."""
    suspects = {}
    for nom in sorted(os.listdir(dossier)):
        chemin = os.path.join(dossier, nom)
        if nom.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
            image = cv2.imread(chemin, 0)
            if image is not None:
                suspects[os.path.splitext(nom)[0].upper()] = image
    return suspects


def comparer(trace, suspects, fonction_score=score):
    """Renvoie la liste (cle, score) triee du meilleur au moins bon."""
    resultats = [(cle, fonction_score(trace, img)) for cle, img in suspects.items()]
    return sorted(resultats, key=lambda x: x[1], reverse=True)


def extraire_code(phrase):
    """Le code est ce qui suit 'LE CODE EST' dans la phrase dechiffree."""
    phrase = " ".join(phrase.upper().split())   # les retours a la ligne deviennent des espaces
    m = re.search(r"LE CODE EST ([A-Z0-9]+)", phrase)
    return m.group(1) if m else None


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    trace = cv2.imread(sys.argv[1], 0)
    suspects = charger_suspects(sys.argv[2])
    fonction = score_echelles if "--echelle" in sys.argv else score
    resultats = comparer(trace, suspects, fonction)

    print("Suspect      Score")
    for cle, s in resultats:
        print(f"{cle:<12} {s:.3f}{'  <-- au-dessus du seuil' if s > SEUIL else ''}")

    dossier_donnees = os.path.dirname(os.path.normpath(sys.argv[2]))
    ecrire_tableau(resultats, os.path.join(dossier_donnees, "scores.md"))
    print("\nTableau ecrit dans", os.path.join(dossier_donnees, "scores.md"), "(%d suspects testes)" % len(resultats))

    cle, meilleur = resultats[0]
    if meilleur <= SEUIL:
        print(f"\nAucun score ne depasse {SEUIL} : personne n'a ce doigt (ou il manque des empreintes).")
        print("Reponse si tous les suspects ont ete testes : INCONNU")
        return
    if len(resultats) > 1 and resultats[1][1] > SEUIL:
        print("\nAttention : plusieurs scores depassent le seuil, on garde le plus eleve (faux jumeau ?).")
    print(f"\nCoupable : {cle} (score {meilleur:.3f}) ; ecart avec le suivant : {meilleur - resultats[1][1]:.3f}")
    chemin_coupable = chemin_suspect(sys.argv[2], cle)
    valeur, angle, zone = localiser(trace, suspects[cle])
    sortie = os.path.join(dossier_donnees, "coupable_annote.png")
    annoter(chemin_coupable, zone, angle, valeur, sortie)
    print("Empreinte annotee :", sortie)
    chemin_msg = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else "message.txt"
    with open(chemin_msg, encoding="utf-8") as f:
        phrase = vigenere_dechiffrer(f.read(), cle)
    print("Phrase dechiffree :", " ".join(phrase.split()))
    print("Code :", extraire_code(phrase))


if __name__ == "__main__":
    main()
