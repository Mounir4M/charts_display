# Prompts ChatGPT — Reel 02 « قصيرة فالقامة؟ 3 تفاصيل قبل ما تشري السروال »

**Principe : une seule femme, un seul cadrage, un seul décor.** Génère d'abord `01_hero`, puis fais toutes les autres images en **modifiant cette même image** (« édite l'image précédente, change uniquement… »). Ne demande jamais une nouvelle génération « from scratch » : elle changerait le visage, les jambes ou la hauteur de caméra.

## Articles (corrigés)
| Article | Couleur réelle | À joindre comme référence dans ChatGPT |
|---|---|---|
| Pantalon en twill taille haute, coupe wide leg — **GBL73** | **camel** (beige foncé chaud, pas un brun chocolat) | la photo de la fiche (`ref_GBL73_look.jpg` et `07_pantalon_fiche.jpg`) |
| Jean droit taille haute **bleu clair — BUN06** (entrejambe env. 70 cm), remplace le jean brut ACF58 | bleu clair délavé | la photo de la fiche (`ref_BUN06_look.jpg` et `08_jean_fiche.jpg`) |

Les bottines sont **camel, assorties au pantalon** (même teinte) dans `01_hero` et toutes les images dérivées. Seule l'image `04a` a des bottines ivoire.
Ne montre ni prix, ni promotion, ni disponibilité. Les entrejambes (≈ 80 cm / ≈ 70 cm) sont des repères, pas des modèles « spécial petite » : ne pas les écrire à l'écran.

## Règles communes (à coller au début de la conversation)
> Photos réalistes de mode, format vertical 9:16 (1024×1792 ou le plus proche), lumière naturelle dorée, décor sobre : mur plâtré ivoire, parquet clair, bois chaud, une touche marocaine très discrète (arche ou zellige flou en arrière-plan). Palette : camel, ivoire, bois chaud, chocolat en touche. Aucun texte, aucun logo, aucun prix, aucune marque lisible. **Femme adulte petite (environ 1m55), proportions naturelles, jambes non allongées**, cheveux châtain foncé ondulés mi-longs, maquillage naturel. **Même femme, même pose (debout de face, bras le long du corps), même cadrage plein pied, même hauteur de caméra (hauteur de hanche), même décor dans toutes les images.** Un seul détail change d'une image à l'autre.

## Images à produire (noms de fichier à me renvoyer)

| Fichier | Prompt |
|---|---|
| `01_hero.png` | Plein pied de la femme avec le pantalon en twill **camel** taille haute, coupe wide leg, de la photo jointe (garde surpiqûres, poches, passants, fermeture), une maille fine ivoire à manches longues portée par-dessus le pantalon (non rentrée), et des **bottines camel assorties au pantalon**. Debout de face, cadrage tête aux pieds avec de l'air au-dessus de la tête. |
| `02a_taille_dehors.png` | **Édite 01_hero** : rien ne change, la maille reste portée par-dessus (image « avant »). |
| `02b_taille_rentree.png` | **Édite 01_hero** : change uniquement la maille, qui est maintenant rentrée dans le pantalon seulement sur le devant, de façon naturelle, de sorte que la taille haute et la ceinture soient visibles. Même pose, cadrage, pantalon et bottines. |
| `03a_longueur_trop_long.png` | **Édite 02b** : change uniquement la longueur du pantalon, légèrement trop long, avec un peu de tissu qui s'accumule et recouvre les bottines. Même largeur de jambe et même coupe. |
| `03b_longueur_ajuste.png` | **Édite 03a** : change uniquement l'ourlet, remonté proprement (retouche chez le couturier) pour que le pantalon tombe juste à la cheville sur les bottines, sans toucher le sol. Même largeur et même coupe. |
| `03c_ourlet_detail.png` | Gros plan bas (caméra au niveau des chevilles) sur l'ourlet ajusté du pantalon camel et sur les bottines camel, même sol, même lumière, aucune main. |
| `04a_couleur_ivoire.png` | **Édite 03b** : change uniquement la couleur des bottines, qui deviennent **ivoire**. Forme, hauteur de tige et semelle identiques. |
| `04b_couleur_camel.png` | **Édite 03b** : bottines **camel assorties au pantalon** (identiques à 03b). Forme, hauteur de tige et semelle identiques à 04a. |
| `05_final_mouvement.png` | **Édite 03b** : même femme et même tenue, prise en pleine marche vers la caméra (un pas), cheveux légèrement en mouvement, même décor. |
| `06_jean.png` | Même femme, même cadrage et même décor, avec le **jean droit taille haute bleu clair** de la photo jointe (BUN06, longueur cheville, jambe droite), la maille fine ivoire **rentrée devant**, et les mêmes bottines camel. |
| `07_pantalon_fiche` | Déjà prêt : `refs/07_pantalon_fiche.jpg` (recadrage de ta capture GBL73, sans prix). |
| `08_jean_fiche` | Déjà prêt : `refs/08_jean_fiche.jpg` (recadrage de ta capture BUN06, sans prix). |

## Vérifications avant de m'envoyer
- Aucun texte parasite dans les images, aucun prix, aucune promotion.
- La femme, ses proportions et la hauteur de caméra sont identiques dans 01 à 05.
- Entre 03a et 03b **seul l'ourlet change** ; entre 04a et 04b **seule la couleur des bottines change** ; entre 02a et 02b **seule la maille change**.
- Le pantalon reste camel sur toutes les images (pas de dérive vers le chocolat).
- Ne pas allonger ses jambes pour « faire grande » : l'épisode parle justement d'une silhouette petite.

## Décisions validées
- Signature vocale de l'épisode 1 insérée dans la pause après l'accroche (mini-jingle avant).
- Vitesse 1,1× sur toute la vidéo (durée finale ≈ 55 s).
