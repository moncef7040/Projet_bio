"""CryptoBox - briques 1 et 2 : Cesar, Substitution, Transposition par colonnes, Vigenere + casseur.
Aucune bibliotheque de cryptographie (unicodedata et collections servent seulement
a retirer les accents et a compter les lettres)."""
import unicodedata
from collections import Counter

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def nettoyer(texte):
    """Met en majuscules et ne garde que A-Z."""
    return "".join(c for c in texte.upper() if c in ALPHABET)


# ---------- Cesar ----------
def cesar_chiffrer(msg, k):
    return "".join(ALPHABET[(ALPHABET.index(c) + k) % 26] for c in nettoyer(msg))


def cesar_dechiffrer(msg, k):
    return cesar_chiffrer(msg, -k)


def cesar_force_brute(msg):
    """Teste les 25 cles (1 a 25) et renvoie la liste (k, texte)."""
    return [(k, cesar_dechiffrer(msg, k)) for k in range(1, 26)]


# ---------- Substitution ----------
def verifier_cle_substitution(cle):
    cle = nettoyer(cle)
    if len(cle) != 26 or set(cle) != set(ALPHABET):
        raise ValueError("La cle doit contenir les 26 lettres, chacune une seule fois.")
    return cle


def substitution_chiffrer(msg, cle):
    cle = verifier_cle_substitution(cle)
    return "".join(cle[ALPHABET.index(c)] for c in nettoyer(msg))


def substitution_dechiffrer(msg, cle):
    cle = verifier_cle_substitution(cle)
    return "".join(ALPHABET[cle.index(c)] for c in nettoyer(msg))


# ---------- Transposition par colonnes ----------
def ordre_colonnes(mot):
    """Indices des colonnes dans l'ordre alphabetique du mot-cle
    (egalite : la lettre la plus a gauche passe en premier)."""
    return sorted(range(len(mot)), key=lambda i: (mot[i], i))


def transposition_chiffrer(msg, mot):
    msg, mot = nettoyer(msg), nettoyer(mot)
    n = len(mot)
    if n == 0:
        raise ValueError("Le mot-cle doit contenir au moins une lettre.")
    while len(msg) % n != 0:
        msg += "X"   # remplissage : ces X restent a la fin apres dechiffrement
    lignes = [msg[i:i + n] for i in range(0, len(msg), n)]
    return "".join("".join(ligne[c] for ligne in lignes) for c in ordre_colonnes(mot))


def transposition_dechiffrer(msg, mot):
    msg, mot = nettoyer(msg), nettoyer(mot)
    n = len(mot)
    if n == 0:
        raise ValueError("Le mot-cle doit contenir au moins une lettre.")
    if len(msg) % n != 0:
        raise ValueError("La longueur du message doit etre un multiple de la longueur du mot-cle.")
    nb_lignes = len(msg) // n
    colonnes = {}
    for pos, c in enumerate(ordre_colonnes(mot)):
        colonnes[c] = msg[pos * nb_lignes:(pos + 1) * nb_lignes]
    return "".join(colonnes[c][r] for r in range(nb_lignes) for c in range(n))


# ---------- Vigenere (brique 2, partie A) ----------
def normaliser(texte):
    """Majuscules, accents retires (Cle a l'ecole -> CLE A L'ECOLE).
    Contrairement a nettoyer(), on garde espaces, chiffres et ponctuation."""
    texte = unicodedata.normalize("NFD", texte.upper())
    return "".join(c for c in texte if unicodedata.category(c) != "Mn")


def _vigenere(texte, cle, signe):
    cle = "".join(c for c in normaliser(cle) if c in ALPHABET)
    if not cle:
        raise ValueError("La cle doit contenir au moins une lettre.")
    sortie, i = [], 0
    for c in normaliser(texte):
        if c in ALPHABET:
            k = ALPHABET.index(cle[i % len(cle)])   # la cle n'avance que sur les lettres
            sortie.append(ALPHABET[(ALPHABET.index(c) + signe * k) % 26])
            i += 1
        else:
            sortie.append(c)                         # espaces, chiffres, ponctuation recopies
    return "".join(sortie)


def vigenere_chiffrer(texte, cle):
    return _vigenere(texte, cle, +1)


def vigenere_dechiffrer(texte, cle):
    return _vigenere(texte, cle, -1)


# ---------- Casseur de Vigenere (brique 2, partie B) ----------
def lettres_seules(texte):
    return "".join(c for c in normaliser(texte) if c in ALPHABET)


def casser_vigenere(chiffre, L):
    """Retrouve la cle de longueur L : dans chaque colonne, la lettre la plus
    frequente est un E chiffre."""
    lettres = lettres_seules(chiffre)
    cle = ""
    for j in range(L):
        colonne = lettres[j::L]
        frequente = Counter(colonne).most_common(1)[0][0]
        decalage = (ALPHABET.index(frequente) - ALPHABET.index("E")) % 26
        cle += ALPHABET[decalage]
    return cle


MOTS_FR = (" LE ", " LA ", " LES ", " DE ", " DES ", " ET ", " UN ", " UNE ", " EST ", " QUE ", " EN ", " DU ")


def score_francais(texte):
    """Nombre de petits mots francais courants trouves : sert a juger si un texte est lisible."""
    t = " " + " ".join(normaliser(texte).split()) + " "
    return sum(t.count(m) for m in MOTS_FR)


def casser_longueur_inconnue(chiffre, Lmax=10):
    """Bonus : essaie L = 2..Lmax et garde la plus petite longueur dont le texte est lisible."""
    scores = {}
    for L in range(2, Lmax + 1):
        cle = casser_vigenere(chiffre, L)
        scores[L] = (score_francais(vigenere_dechiffrer(chiffre, cle)), cle)
    seuil = max(s for s, _ in scores.values()) * 0.5
    for L in range(2, Lmax + 1):
        if scores[L][0] >= seuil:
            return L, scores[L][1]


# ---------- Tests ----------
def tests():
    assert cesar_chiffrer("BONJOUR", 3) == "ERQMRXU"
    assert cesar_dechiffrer("ERQMRXU", 3) == "BONJOUR"
    cle = "QWERTYUIOPASDFGHJKLZXCVBNM"
    assert substitution_chiffrer("ATTAQUE", cle) == "QZZQJXT"
    assert substitution_dechiffrer("QZZQJXT", cle) == "ATTAQUE"
    assert transposition_chiffrer("RENDEZVOUSAMIDI", "PORTE") == "ESIEVMRZANOIDUD"
    assert transposition_dechiffrer("ESIEVMRZANOIDUD", "PORTE") == "RENDEZVOUSAMIDI"
    # brique 2
    assert vigenere_chiffrer("ATTAQUE A L'AUBE", "CLE") == "CEXCBYG L P'CFFG"
    assert vigenere_chiffrer("LA CLE, 14H", "TP") == "EP VAX, 14W"
    assert vigenere_dechiffrer("CEXCBYG L P'CFFG", "CLE") == "ATTAQUE A L'AUBE"
    assert normaliser("Cl\u00e9 \u00e0 l'\u00e9cole") == "CLE A L'ECOLE"
    print("Tous les tests passent.")


# ---------- Challenge brique 1 : binome 41 ----------
def challenge():
    intercepte = "MXJIWXSKSXBX"
    cle_sub = "IFZRYHDJUBQEPCKXGMANVLSTOW"
    mot_cle = "CHAISE"
    # Ordre de chiffrement : Cesar -> Substitution -> Transposition
    # On retire donc : Transposition, puis Substitution, puis Cesar.
    etape1 = transposition_dechiffrer(intercepte, mot_cle)
    etape2 = substitution_dechiffrer(etape1, cle_sub)
    print("Apres transposition :", etape1)
    print("Apres substitution  :", etape2)
    for k, texte in cesar_force_brute(etape2):
        print(f"k = {k:2d} : {texte}")


# ---------- Challenge brique 2 : flag Vigenere (cle donnee) ----------
def challenge2():
    print("Flag Vigenere :", vigenere_dechiffrer("MJKWLVAE", "LVRKAFCG"))


# ---------- Casseur en ligne de commande ----------
def casser_fichier(chemin, L=None):
    with open(chemin, encoding="utf-8") as f:
        texte = f.read()
    if L is None:
        L, cle = casser_longueur_inconnue(texte)
    else:
        cle = casser_vigenere(texte, L)
    print("Longueur :", L, "| Cle :", cle)
    print(vigenere_dechiffrer(texte, cle)[:300])


# ---------- Menu terminal ----------
def menu():
    while True:
        print("\n=== CryptoBox ===")
        print("1. Cesar chiffrer   2. Cesar dechiffrer   3. Cesar force brute")
        print("4. Substitution chiffrer   5. Substitution dechiffrer")
        print("6. Transposition chiffrer  7. Transposition dechiffrer")
        print("8. Vigenere chiffrer   9. Vigenere dechiffrer")
        print("10. Casser Vigenere (longueur connue)   11. Casser Vigenere (longueur inconnue)")
        print("0. Quitter")
        choix = input("Choix : ").strip()
        try:
            if choix == "0":
                break
            msg = input("Message : ")
            if choix == "1":
                print(cesar_chiffrer(msg, int(input("Cle k : "))))
            elif choix == "2":
                print(cesar_dechiffrer(msg, int(input("Cle k : "))))
            elif choix == "3":
                for k, t in cesar_force_brute(msg):
                    print(f"k = {k:2d} : {t}")
            elif choix == "4":
                print(substitution_chiffrer(msg, input("Cle (26 lettres) : ")))
            elif choix == "5":
                print(substitution_dechiffrer(msg, input("Cle (26 lettres) : ")))
            elif choix == "6":
                print(transposition_chiffrer(msg, input("Mot-cle : ")))
            elif choix == "7":
                print(transposition_dechiffrer(msg, input("Mot-cle : ")))
            elif choix == "8":
                print(vigenere_chiffrer(msg, input("Cle : ")))
            elif choix == "9":
                print(vigenere_dechiffrer(msg, input("Cle : ")))
            elif choix == "10":
                L = int(input("Longueur de la cle : "))
                cle = casser_vigenere(msg, L)
                print("Cle :", cle)
                print(vigenere_dechiffrer(msg, cle))
            elif choix == "11":
                resultat = casser_longueur_inconnue(msg)
                if resultat is None:
                    print("Aucune longueur lisible trouvee.")
                else:
                    L, cle = resultat
                    print("Longueur :", L, "| Cle :", cle)
                    print(vigenere_dechiffrer(msg, cle))
            else:
                print("Choix invalide.")
        except ValueError as e:
            print("Erreur :", e)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        tests()
    elif len(sys.argv) > 1 and sys.argv[1] == "challenge":
        challenge()
    elif len(sys.argv) > 1 and sys.argv[1] == "challenge2":
        challenge2()
    elif len(sys.argv) > 2 and sys.argv[1] == "casser":
        casser_fichier(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        menu()
