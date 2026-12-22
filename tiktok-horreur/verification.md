# Vérification de `final.mp4`

Fichier contrôlé : sha256 `1c5326a5e194e630687ad0ba4f5895adefdbb282607bb64a84459276faaa1f93` (68,5 Mo).
Deux passes complètes consécutives sur ce même fichier : aucune erreur retenue. Les réserves sont en fin de page.

| Contrôle | Résultat réel (identique aux deux passes) |
|---|---|
| 1. Images regardées | 12 planches : 1 image/s, puis 1 image/s décalée de 0,5 s. Aucun défaut vu. |
| 2. Whisper / narration | 9 scènes sur 11 identiques. Scènes 1 et 5 : écarts homophones seulement (lue/lu, remarquée/remarqué, personnes/personne). |
| 3. Sous-titres | 91/91 hors scène 9, dans l'ordre, texte identique mot pour mot. Décalage retenu : 0,100 s au maximum (voir « Synchronisation »). |
| 4. Orthographe, accents | Textes affichés relus dans la liste extraite et sur les planches : aucune faute vue. |
| 5. Logique | Lundi 03:11 sortie, compteur 0 ; lundi 03:12 → 1 ; mardi → 2 ; mercredi → 3 ; vrai Adam à la porte : toujours 3 ; fin 3 → 4. |
| 6. Format | 1080x1920, 30 i/s, H.264 + AAC, 167,33 s (2 min 47), 5020 images. |
| 6. Son | -16,8 LUFS, crête vraie -3,0 dBTP, aucun échantillon écrêté. |
| 6. Silences | Silence total seulement à la fin (161,3–162,3 s et 162,5–163,5 s), voulu. Pauses : 1,6 s avant la scène 9, 1,65 s après, 1,65 s après « Un », 1,53 s après « Deux ». |
| Sursaut | Sonnette de la scène 10 (127,2 s) : 5,2 dB au-dessus du deuxième pic. |
| Rythme | 77 plans, le plus long dure 4,08 s. |

## Synchronisation
- 74 débuts mesurés sur l'attaque réelle de la voix, 19 avec Whisper.
- Les horodatages bruts de Whisper dépassent 0,2 s sur 5 sous-titres : « Mercredi, je n'ai pas dormi. » 0,24 ; « Trois. Lundi, mardi, mercredi. » 0,41 ; « Un » 0,41 ; « Deux » 0,345 ; « Trois » 0,445. Après un silence, Whisper situe mal le début du mot ; pour eux, c'est la mesure de l'onde qui est retenue.
- « douze du matin » : Whisper fusionne « 3h12 » ; repère fixé à la main après un test de coupe (précision 0,1 s).

## Scène par scène
Les 11 fichiers de scène ont été contrôlés (format sur la version finale ; transcription lors d'une version antérieure). Ces contrôles ont été faits par lots, **et non strictement après chaque scène** comme demandé.

## Défauts trouvés puis corrigés
- « clochait » prononcé « glochait ».
- Son proche de l'écrêtage à la sonnette.
- Pauses trop longues après « Un » et « Deux ».
- Sous-titre « laisse pas compter » en avance d'environ 0,2 s.
- Textes ou silhouettes hors cadre, horloge du lundi différente entre deux scènes.
- Compteur à 1 alors que l'homme était encore dehors : vu à l'œil, puis ajouté aux contrôles automatiques. Les deux passes ci-dessus sont postérieures à cette correction.

## Non vérifié ou différent de la demande
- **Écoute humaine : aucune.** Je ne peux pas confirmer que la voix est naturelle, que la peur monte, ni qu'elle ne fait jamais « pub ».
- **Voix** : pas de clé ElevenLabs. La liste edge-tts ne proposait qu'une voix masculine fr-FR, Yves ; demander Henri renvoyait le même enregistrement. La vidéo utilise donc `fr-FR-YvesNeural`.
- Trois sous-titres n'ont qu'un mot (« Un. », « Deux. », « Trois. »), par choix.
- L'affichage dans l'application TikTok n'a pas été testé.

## Sources
Sons (drone, vent, porte, escalier, sonnette, vibration) synthétisés par `sources/mix.py`, sans enregistrement externe. Images calculées par `sources/rt.cpp` et `sources/page.html`. Polices : Inter et JetBrains Mono (paquets @fontsource).
