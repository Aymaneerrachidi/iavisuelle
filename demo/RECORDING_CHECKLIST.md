# Checklist de la démonstration vidéo

Durée recommandée : **2 à 3 minutes**. Enregistrer l'écran en 1080p si possible.

## Avant d'enregistrer

- ouvrir `notebooks/05_demo.ipynb` dans Colab ;
- sélectionner un GPU T4 et exécuter toutes les cellules ;
- ouvrir l'URL affichée après `Démonstration prête` ;
- préparer une image simple contenant une action claire ;
- faire une première génération hors enregistrement pour charger le modèle.

## Script à lire

### 0:00–0:20 — objectif

> Prism compare deux petits modèles vision-langage, BLIP Base et GIT Base, en FP16, INT8 et INT4. L'objectif est de produire des légendes tout en mesurant la qualité, la vitesse et la mémoire GPU.

### 0:20–1:20 — interaction

1. Charger l'image préparée.
2. Sélectionner **BLIP Base / INT4**.
3. Cliquer sur la génération.
4. Montrer la légende, la latence et la VRAM.
5. Expliquer que la configuration recommandée utilise 240,53 Mo de VRAM de pic sur le benchmark final.

### 1:20–2:10 — comparaison et résultats

> Le benchmark final utilise les mêmes 500 images pour les six configurations, soit 3 000 prédictions. BLIP INT4 obtient un BLEU-4 de 20,898 contre 20,716 en FP16, avec 54,0 % de VRAM en moins.

Afficher rapidement `results/final/quality_vs_vram.png` ou la diapositive 5.

### 2:10–2:40 — limite et conclusion

> Une légende fluide peut rester incorrecte. Nous avons donc revu humainement 30 cas de désaccord et l'export LoRA reste marqué comme nécessitant une validation humaine. Prism recommande BLIP INT4 comme meilleur compromis observé, pas comme vérité universelle.

## Après l'enregistrement

- vérifier que le texte est lisible et la voix audible ;
- téléverser la vidéo sur Google Drive, YouTube non répertorié ou une plateforme acceptée par l'enseignant ;
- autoriser l'accès avec le lien ;
- coller l'URL dans `demo/video.md` ;
- tester le lien dans une fenêtre privée.
