# Projet_bio - CryptoBox (brique 1, 2, 3 et 4)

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


## Brique 3 : RSA jouet et SHA-256
 
### Utilisation (brique 3)
    python cryptobox.py challenge3               # flags RSA, casse RSA et bonus du TP3
    python cryptobox.py hash abc                 # SHA-256 d'un texte
    python cryptobox.py hashfichier fichier.txt  # SHA-256 d'un fichier
    python cryptobox.py comparer a.txt b.txt     # fichiers identiques ou modifiés ?
    python cryptobox.py mdp EMPREINTE 4          # retrouve un mot de passe de 4 lettres
 
Le menu interactif a aussi les options 12 à 19 (RSA et SHA-256). `python cryptobox.py test` vérifie aussi les exemples du TP3.
 
Conventions RSA : A = 0, B = 1 ... Z = 25, chaque lettre est chiffrée seule (un mot de 8 lettres donne 8 nombres), il faut n > 25. `hashlib` est utilisé uniquement pour SHA-256, comme le permet le sujet.
 
### Partie A : RSA jouet
Aucune fonction toute faite : pas de `pow(m, e, n)`, tout est codé avec des boucles simples.
1. `e_valide(e, phi)` : aucun nombre de 2 à e ne doit diviser à la fois e et φ.
2. `trouver_d(e, phi)` : on essaie d = 1, 2, 3... jusqu'à `(e * d) mod phi = 1`.
3. `puissance_mod(m, e, n)` : `r = 1`, puis e fois `r = (r * m) mod n`.
4. `rsa_generer_cles(p, q, e)` : vérifie que p et q sont premiers, calcule `n = p * q` et `phi = (p - 1) * (q - 1)`, vérifie e, puis trouve d. Renvoie la clé publique `(n, e)` et la clé privée `(n, d)`.
5. Chiffrer : `c = puissance_mod(m, e, n)`. Déchiffrer : `m = puissance_mod(c, d, n)`. Pour un mot, chaque lettre est chiffrée seule (`rsa_chiffrer_mot`, `rsa_dechiffrer_mot`).
6. Casser une clé : `rsa_casser(n, e)` essaie les diviseurs 2, 3, 4... de n pour trouver p et q, calcule φ, puis d. La sécurité de RSA repose sur la difficulté de cette factorisation : instantanée pour un n minuscule, impossible pour un n de 2048 bits.
 
Exemples du sujet (vérifiés par `python cryptobox.py test`) :
- p = 5, q = 11, e = 3 donne n = 55, φ = 40, d = 27 ; chiffrer 9 donne 14, déchiffrer 14 donne 9 ; `BSD` donne `1 2 27`
- p = 61, q = 53, e = 17 donne n = 3233, d = 2753 ; chiffrer 65 donne 2790
 
### Partie B : empreintes SHA-256
- `sha256_hex(texte)` : empreinte de 64 caractères hexadécimaux d'un texte.
- `sha256_fichier(chemin)` : empreinte d'un fichier, lu par blocs en binaire.
- `comparer_fichiers(a, b)` : deux fichiers sont identiques si leurs empreintes sont égales, sinon ils ont été modifiés.
- Bonus : `casser_mot_de_passe(empreinte, 4)` calcule l'empreinte de AAAA, AAAB... jusqu'à ZZZZ (26⁴ = 456 976 essais) et garde le mot qui correspond. SHA-256 étant à sens unique, la force brute est la seule méthode, d'où l'intérêt d'un mot de passe long et d'un sel.
 
Exemples vérifiés : `abc` donne `ba7816bf...15ad`, le texte vide donne `e3b0c442...b855`, `BSD` donne `49d9777d...6d93`.
 
### Résultats TP3 (groupe 41)
- Flag RSA : `INPETJTH`
- Flag casse RSA : `HXMJXZQL` (n = 31243 = 157 x 199, d = 18533)
- Bonus mot de passe : `RMLA`
 
### Captures d'écran (brique 3)
<img width="976" height="695" alt="Capture d&#39;écran 2026-12-07 143949" src="https://github.com/user-attachments/assets/4d1b5f9b-b6cc-40e6-b568-e4d0a9e3dc84" />

## Séance 4 : enquête « L'interro a fuité » (biométrie)
 
### Utilisation
    python enquete.py enquete/trace.png enquete/suspects enquete/message.txt
 
Dossier `enquete/` : `trace.png` (la trace relevée sur la clé USB), `message.txt` (le message chiffré avec Vigenère) et `suspects/` (une empreinte par fichier, **nommée avec sa clé** : `SAFRAN.png`). Les empreintes de la promo ont été rassemblées via le Drive partagé sur Discord. `enquete.py` utilise `vigenere_dechiffrer` de `cryptobox.py`.
 
### Comment ça marche
1. Pour chaque suspect, on calcule le score du sujet (OpenCV) : la trace est réduite de moitié, tournée de -60° à +60° par pas de 3°, puis son **centre** est cherché dans l'empreinte par corrélation normalisée (`cv2.matchTemplate`, `TM_CCOEFF_NORMED`). Le meilleur score sur tous les angles est gardé.
2. Les suspects sont classés par score. **Seuil : 0,60.** Au-dessus, c'est le coupable ; sa clé est la clé de Vigenère.
3. Le message est déchiffré avec cette clé (les retours à la ligne ne sont pas des lettres). Le code est le mot après « LE CODE EST ».
4. Si aucun score ne dépasse 0,60 sur toute la promo, la réponse est `INCONNU` (le faux doigt).
5. Le programme écrit aussi le tableau des scores (`enquete/scores.md`) et l'empreinte annotée du coupable (`enquete/coupable_annote.png`).
 
### Résultat
- **Coupable : SAFRAN**, score **0,773** (seuil 0,60).
- Phrase déchiffrée : « LA PREMIERE QUALITE D'UN DETECTIVE, C'EST DE RELIRE SA CONSIGNE AVANT DE PARIER. LE CODE EST BAGUETTE. »
- **Code : `BAGUETTE`**
 
### Le piège rencontré : le faux jumeau
Plusieurs empreintes ressemblent à la trace (scores entre 0,30 et 0,47), mais une seule est très au-dessus des autres. Le suspect le plus proche après SAFRAN est **SEQUOIA (0,469)** : c'est le « faux jumeau », une empreinte qui ressemble à la trace mais dont le score reste sous le seuil de 0,60, avec un écart de 0,304 avec SAFRAN. Le seuil évite de le prendre pour le coupable. Avec un seuil trop bas (par exemple 0,40), SEQUOIA, CORIANDRE et NOYER auraient tous été retenus, et il aurait fallu choisir entre plusieurs clés. La vérification finale est le déchiffrement : avec la clé SAFRAN, on obtient une phrase lisible en français.
 
### Tableau de tous les scores (49 suspects testés)
| Rang | Suspect | Score | Seuil 0,60 |
|---|---|---|---|
| 1 | SAFRAN | 0.773 | **dépassé** |
| 2 | SEQUOIA | 0.469 | non |
| 3 | CORIANDRE | 0.423 | non |
| 4 | NOYER | 0.409 | non |
| 5 | BAMBOU | 0.396 | non |
| 6 | FIGUIER | 0.396 | non |
| 7 | CYPRES | 0.387 | non |
| 8 | AMANDE | 0.379 | non |
| 9 | HETRE | 0.375 | non |
| 10 | CERISIER | 0.374 | non |
| 11 | ERABLE | 0.373 | non |
| 12 | PIMENT | 0.371 | non |
| 13 | POIVRIER | 0.369 | non |
| 14 | ROMARIN | 0.359 | non |
| 15 | MIMOSA | 0.352 | non |
| 16 | BASILIC | 0.341 | non |
| 17 | ACACIA | 0.337 | non |
| 18 | CHENE | 0.335 | non |
| 19 | NOISETTE | 0.335 | non |
| 20 | CUMIN | 0.333 | non |
| 21 | JASMIN | 0.331 | non |
| 22 | SAPIN | 0.328 | non |
| 23 | LILAS | 0.327 | non |
| 24 | LAVANDE | 0.326 | non |
| 25 | GINGEMBRE | 0.321 | non |
| 26 | MELEZ | 0.318 | non |
| 27 | MELEZE | 0.318 | non |
| 28 | CANNELLE | 0.313 | non |
| 29 | MYRTILLE | 0.310 | non |
| 30 | TULIPE | 0.308 | non |
| 31 | EBENE | 0.308 | non |
| 32 | PECHER | 0.305 | non |
| 33 | PEUPLIER | 0.305 | non |
| 34 | PLATANE | 0.303 | non |
| 35 | ANIS | 0.301 | non |
| 36 | VANILLE | 0.300 | non |
| 37 | ORANGER | 0.299 | non |
| 38 | FRAMBOISE | 0.294 | non |
| 39 | OLIVIER | 0.287 | non |
| 40 | ORCHIDEE | 0.285 | non |
| 41 | GLYCINE | 0.284 | non |
| 42 | MENTHE | 0.281 | non |
| 43 | MUSCADE | 0.281 | non |
| 44 | BOULEAU | 0.279 | non |
| 45 | PIVOINE | 0.272 | non |
| 46 | TAMARIN | 0.270 | non |
| 47 | COTON | 0.269 | non |
| 48 | FUSAIN | 0.250 | non |
| 49 | CITRON | 0.062 | non |
 
### Bonus : empreinte du coupable annotée
Le rectangle rouge montre la zone de l'empreinte SAFRAN où la trace a été prise (centre de la trace, après rotation) :
 
![Empreinte de SAFRAN annotée](enquete/coupable_annote.png)
 
### Captures d'écran

<img width="975" height="722" alt="Capture d&#39;écran 2026-12-20 142918" src="https://github.com/user-attachments/assets/e6519f4d-f63c-4946-bb75-30493825329c" />

<img width="1077" height="722" alt="Capture d&#39;écran 2026-12-20 142936" src="https://github.com/user-attachments/assets/e8a8f518-1c5c-4ba0-92d2-c9307f490a1f" />

<img width="1058" height="720" alt="Capture d&#39;écran 2026-12-20 143003" src="https://github.com/user-attachments/assets/45a6cbfe-5a19-4af0-90c6-f00429664a2d" />
