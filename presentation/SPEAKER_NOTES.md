# Notes de soutenance — 10 minutes

## Slide 1 — 0:00 à 1:00
Présenter le problème : les légendes automatiques peuvent accélérer la création d’un corpus LoRA, mais une phrase fluide peut être fausse. Annoncer la comparaison 2 × 3 × 500.

## Slide 2 — 1:00 à 2:00
Expliquer les trois hypothèses. Définir simplement FP16, INT8 et INT4. Insister sur le compromis, pas sur un classement abstrait.

## Slide 3 — 2:00 à 3:10
Décrire Flickr8k, les cinq références, la seed, les paramètres identiques et le warm-up exclu. Dire que chaque configuration voit exactement les mêmes images.

## Slide 4 — 3:10 à 4:20
Montrer l’architecture : dashboard pour la démonstration, runner CSV pour le benchmark long, persistance et reprise. Mentionner les tests et la limite de 12 Go.

## Slide 5 — 4:20 à 5:40
Lire le graphique qualité-mémoire. Donner les deux chiffres qui justifient le choix recommandé. Ne pas lire tout le tableau.

## Slide 6 — 5:40 à 6:50
Comparer médiane, dispersion et p95. Expliquer pourquoi le premier passage est exclu.

## Slide 7 — 6:50 à 8:10
Montrer deux succès et deux erreurs. Distinguer erreur d’objet, d’action, de comptage ou attribut sensible. Rappeler que BLEU/ROUGE ne voient pas tout.

## Slide 8 — 8:10 à 9:15
Formuler la recommandation, sa limite et l’usage prévu. Dire que le JSONL LoRA exige une validation humaine.

## Démo — 9:15 à 10:00
Charger une image, générer une légende, ouvrir un run terminé et exporter le CSV. Garder une capture vidéo de secours si le réseau échoue.

## Questions probables
- Pourquoi pas CLIPScore ? Extension utile, mais BLEU/ROUGE + revue humaine suffisent au protocole actuel.
- Pourquoi Flickr8k ? Taille compatible avec le budget, cinq références et benchmark classique.
- Pourquoi un seul GPU ? Comparabilité des mesures et contrainte du projet.
- Peut-on utiliser les légendes directement pour LoRA ? Non : elles sont des pré-annotations à valider.
