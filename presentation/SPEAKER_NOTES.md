# Notes de soutenance — 10 minutes

**Présentateurs :** Aymane Er-Rachidi et Oussama Essalhi

**Encadrant :** Elhassouni Mohamed

## Slide 1 — 0:00 à 1:00 · Accroche

« Une légende automatique peut être fluide tout en étant fausse. Notre question est donc simple : que perd un modèle vision-langage quand on réduit sa précision numérique ? Prism compare deux petits VLMs, BLIP Base et GIT Base, en FP16, INT8 et INT4 sur exactement les mêmes images. »

Annoncer les trois chiffres visibles : 3 000 prédictions, 54,0 % de VRAM économisée et BLIP INT4 comme recommandation finale.

## Slide 2 — 1:00 à 2:00 · Problème

Définir un VLM en une phrase : un modèle qui reçoit une image et génère du texte. Expliquer FP16, INT8 et INT4 sans détailler les formats binaires. Présenter H1, H2 et H3 comme des hypothèses, pas comme des résultats déjà connus.

## Slide 3 — 2:00 à 3:10 · Protocole

Expliquer la matrice : 500 images Flickr8k × deux modèles × trois précisions. Chaque image possède cinq références humaines. Les paramètres restent identiques : beam search 3, maximum 40 tokens, seed 42. Le premier passage de chaque configuration est un warm-up exclu des temps.

## Slide 4 — 3:10 à 4:20 · Ingénierie

Montrer le flux image → API → runner → moteur → artefacts. Insister sur les checkpoints ligne par ligne et la reprise après une déconnexion Colab. Citer le hash du manifeste, l'environnement Tesla T4 et les 13 tests locaux.

## Slide 5 — 4:20 à 5:40 · Qualité et mémoire

Lire le graphique de gauche à droite. BLIP INT8 obtient le meilleur BLEU-4, mais BLIP INT4 reste à moins d'un point tout en minimisant la VRAM. Donner les chiffres : BLEU-4 20,898 ; VRAM 240,53 Mo ; réduction de 54,0 % par rapport à BLIP FP16.

## Slide 6 — 5:40 à 6:50 · Latence

Expliquer que quantifier ne signifie pas automatiquement accélérer. BLIP INT8 est environ 3,2 fois plus lent en moyenne que BLIP FP16 sur cette pile bitsandbytes/T4. Le gain principal est ici la mémoire, pas la vitesse.

## Slide 7 — 6:50 à 8:10 · Revue humaine

Présenter les 30 cas de désaccord. Les erreurs dominantes concernent les actions et les objets ; 18 cas ont une sévérité 2 ou 3. Donner deux exemples concrets : un saut réduit à un mouvement générique et un monocycle confondu avec un vélo. Rappeler que BLEU et ROUGE ne suffisent pas.

## Slide 8 — 8:10 à 9:15 · Conclusion

Formuler la décision : « Nous retenons BLIP Base INT4 comme meilleur compromis observé, pas comme meilleur modèle universel. » Rappeler les limites : Flickr8k ancien et anglophone, un seul GPU, métriques lexicales. L'export LoRA reste marqué comme nécessitant une validation humaine.

## Démonstration — 9:15 à 10:00

Charger une image dans le dashboard, choisir BLIP Base / INT4, générer une légende et montrer la latence ainsi que la VRAM. Si le réseau est instable, utiliser la vidéo de secours et ouvrir ensuite `results/final/metrics.csv`.

## Questions probables

- **Pourquoi Flickr8k ?** Taille compatible avec Colab et cinq références par image.
- **Pourquoi pas CLIPScore ?** Extension pertinente ; le protocole actuel combine BLEU/ROUGE et revue humaine.
- **Pourquoi BLIP INT4 plutôt que BLIP INT8 ?** INT8 gagne 0,815 point BLEU-4, mais consomme davantage de VRAM et est beaucoup plus lent.
- **Peut-on entraîner une LoRA directement avec ces légendes ?** Non. Elles sont des pré-annotations à valider.
- **Le projet respecte-t-il 12 Go ?** Oui. Le maximum mesuré est 522,46 Mo de VRAM sur les six configurations.
