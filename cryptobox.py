"""CryptoBox - briques 1 a 3 : Cesar, Substitution, Transposition par colonnes, Vigenere + casseur,
RSA jouet et empreintes SHA-256.
Aucune bibliotheque de cryptographie pour les chiffrements : unicodedata et collections servent
a retirer les accents et a compter les lettres, itertools a la force brute, et hashlib
uniquement pour calculer SHA-256."""
import unicodedata
from collections import Counter
import hashlib     
import itertools    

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

# ---------- RSA jouet (brique 3, partie A) ----------
# Code a la main : sans bibliotheque RSA ni fonction de puissance modulaire toute faite.
def est_premier(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def e_valide(e, phi):
    """Aucun nombre de 2 a e ne doit diviser a la fois e et phi (et 1 < e < phi)."""
    if not 1 < e < phi:
        return False
    return all(not (e % k == 0 and phi % k == 0) for k in range(2, e + 1))


def trouver_d(e, phi):
    """Essaie d = 1, 2, 3... jusqu'a (e * d) mod phi = 1."""
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d
    raise ValueError("Aucun d ne convient.")


def puissance_mod(m, e, n):
    """r = 1, puis e fois : r = (r * m) mod n."""
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def rsa_generer_cles(p, q, e):
    """Renvoie ((n, e), (n, d)) : cle publique et cle privee."""
    if not (est_premier(p) and est_premier(q)):
        raise ValueError("p et q doivent etre premiers.")
    if p == q:
        raise ValueError("p et q doivent etre differents.")
    n, phi = p * q, (p - 1) * (q - 1)
    if n <= 25:
        raise ValueError("Il faut n > 25.")
    if not e_valide(e, phi):
        raise ValueError("e n'est pas valide : il doit etre premier avec phi = %d." % phi)
    return (n, e), (n, trouver_d(e, phi))


def rsa_chiffrer(m, cle_publique):
    n, e = cle_publique
    return puissance_mod(m, e, n)


def rsa_dechiffrer(c, cle_privee):
    n, d = cle_privee
    return puissance_mod(c, d, n)


def rsa_chiffrer_mot(mot, cle_publique):
    """Une lettre = un nombre (A = 0 ... Z = 25), chaque lettre chiffree seule."""
    if cle_publique[0] <= 25:
        raise ValueError("Il faut n > 25.")
    return [rsa_chiffrer(ALPHABET.index(c), cle_publique) for c in nettoyer(mot)]


def rsa_dechiffrer_mot(nombres, cle_privee):
    lettres = [rsa_dechiffrer(c, cle_privee) for c in nombres]
    if any(not 0 <= x <= 25 for x in lettres):
        raise ValueError("Cle ou message incorrect : un nombre dechiffre n'est pas entre 0 et 25.")
    return "".join(ALPHABET[x] for x in lettres)


def factoriser(n):
    """Essaie les diviseurs 2, 3, 4... jusqu'a trouver p tel que n = p * q."""
    for p in range(2, n):
        if n % p == 0:
            return p, n // p
    return None


def rsa_casser(n, e):
    """Retrouve la cle privee (n, d) a partir de la cle publique (n, e) : p, q, phi, puis d."""
    facteurs = factoriser(n)
    if facteurs is None:
        raise ValueError("n est premier : impossible de le factoriser.")
    p, q = facteurs
    return (n, trouver_d(e, (p - 1) * (q - 1))), p, q


# ---------- Empreintes SHA-256 (brique 3, partie B) ----------
def sha256_hex(texte):
    """Empreinte SHA-256 (64 caracteres hexadecimaux) d'un texte."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin):
    """Empreinte SHA-256 d'un fichier (lu par blocs, en binaire)."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


def comparer_fichiers(chemin1, chemin2):
    """True si les deux fichiers ont la meme empreinte (identiques), False sinon (modifies)."""
    return sha256_fichier(chemin1) == sha256_fichier(chemin2)


def casser_mot_de_passe(empreinte, longueur=4, alphabet=ALPHABET):
    """Bonus : essaie AAAA, AAAB... jusqu'a ZZZZ et garde le mot de meme empreinte."""
    empreinte = empreinte.strip().lower()
    for lettres in itertools.product(alphabet, repeat=longueur):
        mot = "".join(lettres)
        if sha256_hex(mot) == empreinte:
            return mot
    return None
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
        # brique 3
    assert rsa_generer_cles(5, 11, 3) == ((55, 3), (55, 27))
    assert rsa_chiffrer(9, (55, 3)) == 14
    assert rsa_dechiffrer(14, (55, 27)) == 9
    assert rsa_chiffrer_mot("BSD", (55, 3)) == [1, 2, 27]
    assert rsa_dechiffrer_mot([1, 2, 27], (55, 27)) == "BSD"
    assert rsa_generer_cles(61, 53, 17) == ((3233, 17), (3233, 2753))
    assert rsa_chiffrer(65, (3233, 17)) == 2790
    assert rsa_casser(55, 3) == ((55, 27), 5, 11)
    assert sha256_hex("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert sha256_hex("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert sha256_hex("BSD") == "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93"
    assert casser_mot_de_passe(sha256_hex("BAC"), 3) == "BAC"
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

# ---------- Challenge brique 3 ----------
def challenge3():
    # Flag RSA : cle privee connue
    msg1 = [8537, 6894, 794, 2887, 8488, 10668, 8488, 14506]
    print("Flag RSA :", rsa_dechiffrer_mot(msg1, (15023, 8051)))
    # Flag casse RSA : cle publique seule, on factorise n
    msg2 = [16807, 285, 30131, 27806, 285, 17809, 17557, 4836]
    priv, p, q = rsa_casser(31243, 5)
    print("n = %d x %d, cle privee = %s" % (p, q, priv))
    print("Flag casse RSA :", rsa_dechiffrer_mot(msg2, priv))
    # Bonus : mot de passe de 4 lettres
    empreinte = "75fdda8d606fb7bde1f4f34d34f8f468d2882f5e9df368f632c202ce9583c990"
    print("Bonus mot de passe :", casser_mot_de_passe(empreinte, 4))


# ---------- Menu brique 3 ----------
def menu_brique3(choix):
    if choix == "12":
        p, q, e = int(input("p : ")), int(input("q : ")), int(input("e : "))
        pub, priv = rsa_generer_cles(p, q, e)
        print("n =", pub[0], "| phi =", (p - 1) * (q - 1))
        print("Cle publique (n, e) =", pub)
        print("Cle privee   (n, d) =", priv)
    elif choix == "13":
        mot, n, e = input("Mot : "), int(input("n : ")), int(input("e : "))
        print(*rsa_chiffrer_mot(mot, (n, e)))
    elif choix == "14":
        nombres = [int(x) for x in input("Nombres separes par des espaces : ").split()]
        n, d = int(input("n : ")), int(input("d : "))
        print(rsa_dechiffrer_mot(nombres, (n, d)))
    elif choix == "15":
        n, e = int(input("n : ")), int(input("e : "))
        nombres = [int(x) for x in input("Nombres separes par des espaces : ").split()]
        priv, p, q = rsa_casser(n, e)
        print("n =", p, "x", q, "| cle privee (n, d) =", priv)
        print("Message :", rsa_dechiffrer_mot(nombres, priv))
    elif choix == "16":
        print(sha256_hex(input("Texte : ")))
    elif choix == "17":
        print(sha256_fichier(input("Chemin du fichier : ")))
    elif choix == "18":
        f1, f2 = input("Fichier 1 : "), input("Fichier 2 : ")
        print("Identiques" if comparer_fichiers(f1, f2) else "Modifies (empreintes differentes)")
    elif choix == "19":
        mot = casser_mot_de_passe(input("Empreinte SHA-256 : "), 4)
        print("Mot de passe :", mot if mot else "introuvable (4 lettres majuscules)")
# ---------- Menu terminal ----------
def menu():
    while True:
        print("\n=== CryptoBox ===")
        print("1. Cesar chiffrer   2. Cesar dechiffrer   3. Cesar force brute")
        print("4. Substitution chiffrer   5. Substitution dechiffrer")
        print("6. Transposition chiffrer  7. Transposition dechiffrer")
        print("8. Vigenere chiffrer   9. Vigenere dechiffrer")
        print("10. Casser Vigenere (longueur connue)   11. Casser Vigenere (longueur inconnue)")
        print("12. RSA generer les cles   13. RSA chiffrer un mot   14. RSA dechiffrer   15. RSA casser (factoriser n)")
        print("16. SHA-256 d'un texte   17. SHA-256 d'un fichier   18. Comparer 2 fichiers   19. Retrouver un mot de passe (4 lettres)")
        print("0. Quitter")
        choix = input("Choix : ").strip()
        try:
            if choix == "0":
                break
            if choix in ("12", "13", "14", "15", "16", "17", "18", "19"):
                menu_brique3(choix)
                continue    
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
    elif len(sys.argv) > 1 and sys.argv[1] == "challenge3":
        challenge3()
    elif len(sys.argv) > 2 and sys.argv[1] == "hash":
        print(sha256_hex(sys.argv[2]))
    elif len(sys.argv) > 2 and sys.argv[1] == "hashfichier":
        print(sha256_fichier(sys.argv[2]))
    elif len(sys.argv) > 3 and sys.argv[1] == "comparer":
        print("Identiques" if comparer_fichiers(sys.argv[2], sys.argv[3]) else "Modifies")
    elif len(sys.argv) > 2 and sys.argv[1] == "mdp":
        print(casser_mot_de_passe(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4))    
    elif len(sys.argv) > 2 and sys.argv[1] == "casser":
        casser_fichier(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        menu()
