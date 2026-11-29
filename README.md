# Projet_bio - CryptoBox (brique 1 et 2)

Outil de chiffrement classique codé en Python, sans bibliothèque de cryptographie.

Auteurs : Mohamed Moncef Boulmaache et Amine Sissaoui (binôme 41)

## Fonctionnalités
- César : chiffrer, déchiffrer, force brute (25 clés)
- Substitution : chiffrer et déchiffrer avec une clé de 26 lettres
- Transposition par colonnes : chiffrer et déchiffrer avec un mot-clé
- Vigenère : chiffrer et déchiffrer avec un mot-clé (brique 2, partie A)
- Casseur de Vigenère : retrouve la clé d'un texte français quand on connaît sa longueur (partie B)
- Bonus : casseur quand la longueur de la clé est inconnue (essai de L = 2 à 10)
## Utilisation
    python cryptobox.py                       # menu interactif (options 1 à 11)
    python cryptobox.py test                  # tests avec les exemples du sujet
    python cryptobox.py challenge             # déchiffrement du message du TP1
    python cryptobox.py challenge2            # flag Vigenère du TP2 (message + clé donnée)
    python cryptobox.py casser texte.txt 10   # casseur, longueur de clé connue (ici 10)
    python cryptobox.py casser texte.txt      # bonus : longueur de clé inconnue
 
## Conventions
- César, substitution, transposition : lettres majuscules A-Z, sans espaces ni accents (le programme nettoie le texte automatiquement).
- Vigenère : majuscules, accents retirés (`é` devient `E`), mais espaces, chiffres et ponctuation sont recopiés tels quels. La clé n'avance que sur les lettres.
- Transposition : des `X` de remplissage sont ajoutés à la fin du message si besoin ; ils restent après déchiffrement. Un mot-clé vide ou un message de longueur incorrecte lève une `ValueError`.


## Brique 2 : Vigenère
 
### Partie A : chiffrement et déchiffrement
Chiffrer : `C = (M + K) mod 26`. Déchiffrer : `M = (C - K) mod 26` (A = 0, ..., Z = 25).
Une seule fonction interne `_vigenere(texte, cle, signe)` sert aux deux sens (signe +1 ou -1). Un compteur `i` n'avance que si le caractère est une lettre : c'est ce qui fait avancer la clé uniquement sur les lettres.
 
Exemples du sujet (vérifiés par `python cryptobox.py test`) :
- clé `CLE` : `ATTAQUE A L'AUBE` donne `CEXCBYG L P'CFFG`
- clé `TP` : `LA CLE, 14H` donne `EP VAX, 14W`
### Partie B : casseur (longueur L connue)
1. On garde seulement les lettres du texte chiffré.
2. On découpe en L colonnes (`lettres[j::L]`) : chaque colonne est un simple César, car la même lettre de clé s'applique à toutes ses lettres.
3. Dans chaque colonne, la lettre la plus fréquente est un E chiffré (E est la lettre la plus fréquente en français).
4. Décalage = (lettre - E) mod 26 : c'est la lettre de clé.
5. On assemble les L lettres, puis on vérifie en déchiffrant avec la partie A.
### Bonus : longueur inconnue
On essaie L = 2 à 10, on déchiffre avec la clé trouvée et on compte les petits mots français (LE, LA, DE, ET, UN...). On garde la plus petite longueur dont le texte est lisible. Les multiples de la vraie longueur donnent aussi un texte lisible (la clé se répète), mais seule la plus petite compte.
 
## Résultats 
- Flag Vigenère : `BOTMLQYY` (clé `LVRKAFCG`)
- Flag casseur : `MTZEJLEZFM` (L = 10)
- Longueur : `GCGEV` (L = 5)
## Captures d'écran
 

<img width="989" height="673" alt="Capture d&#39;écran 2026-11-29 172353" src="https://github.com/user-attachments/assets/9d0c6285-ba2f-402e-9ea3-eb051b3a61fe" />
