# E126 · Audit de continuité des cours US et retrait de DD et MLI

**L’univers US opérationnel passe de 1 788 à 1 786 titres.** Les listes sous `config/univers`, `config/univers_batch` et `config/univers_bis` ont été nettoyées. La [liste E49 d’origine](../us_e49_univers_20261227/e49_1788.txt) est conservée à l’identique dans la documentation, hors des univers configurables. Les 13 autres fichiers concernés ont gardé leur ordre et tous les autres symboles. Le chargeur des listes US écarte aussi ces deux symboles si un fichier est régénéré.

## Effet sur les prochaines utilisations

- La liste de [us_pipeline](../../../config/univers_batch/univers_filtred_tradable.txt) et celle de [l’IHM](../../../config/univers/univers_filtred_tradable.txt) sont identiques. Les prochains entraînements utilisant ces listes partiront de 1 786 symboles.
- Le modèle actif `model-factory-20261227104347-f84316` garde son contrat de 1 788 titres. Les prédictions internes peuvent encore contenir les deux symboles afin de respecter la population de normalisation et les preuves archivées. L’étape 10 du batch PAPER les retire avant le classement des candidats et la transmission aux portefeuilles virtuels. Le contrôle de risque refuse aussi ces deux entrées. Aucune clôture de position, annulation d’ordre ou modification des comptes n’a été effectuée.
- Les backtests Winner et le pilote SQL vérifient les rangs et scores archivés sur leur population complète, puis écartent les deux titres sans remplacement. Pour un modèle historique, cette convention diffère du nouveau classement PAPER qui peut promouvoir d’autres titres. Les sous-ensembles arbitraires restent refusés. Aucun réentraînement, changement du modèle actif ni modification des données SQL.

## A · Contrôle des prix

Le [protocole](protocole.md) sépare l’effet de la qualité des données de celui du retrait. L’audit porte sur 576 fichiers de barres, huit lots et 24 031 219 lignes, avec recouvrement des années. Les dates vont de janvier 2014 à décembre 2026. Les matrices du rejeu commencent en janvier 2020. Il existe 15 534 527 comparaisons de variations d’ouverture entre sources, avec répétitions entre lots. La référence du rejeu partage une partie des sources avec les lots. Un accord entre les deux ne certifie donc pas le prix.

Pour chaque titre, comparer l’ouverture et la clôture ajustées à la clôture précédente. Recenser les facteurs supérieurs à 1,40 ou inférieurs à son inverse. Comparer les variations à celles du rejeu, fractionnements connus inclus, et signaler un rapport supérieur à 1,15 ou inférieur à son inverse. Ces seuils opérationnels ont été choisis pour l’audit. Une forte variation réelle peut déclencher le premier contrôle. Une échelle constante différente sur toute la série n’implique pas une discontinuité de rendement.

Dans le lot actif, 3 114 025 barres sont présentes. Le contrôle identifie 1 437 lignes invalides ou complétées, 656 sauts de cours et **13 divergences de variation sur cinq titres**. Les groupes peuvent se recouvrir. Les 34 divergences recensées sur l’ensemble des lots renvoient à ces mêmes treize couples titre-date.

| Titre | Dates du désaccord | Lecture des séries |
|:--|:--|:--|
| DD | 3 nov. 2025, 1, 3 et 9 juin 2026 | Écart de facteur 2,39 en novembre côté rejeu. En juin, alternance de facteurs 3 et 1/3 dans les archives. |
| MLI | 1, 3 et 22 juin 2026 | Alternance de facteurs 1/2, 2 et 1/2. |
| KLAC | 1, 3 et 9 juin 2026 | Alternance de facteurs 1/10, 10 et 1/10. |
| SBS | 7 mai 2026 | Facteur 1/5 dans le lot, variation faible dans le rejeu. |
| NVDA | 20 juillet 2021 et 10 juin 2024 | Facteurs 4 et 10 déjà pris en compte dans le rejeu via le [registre local](../../ml/oracle_split_quarantine_20260930.csv). |

**Limite de la reconstruction.** Le contrôle expérimental remet les prix sur une même échelle à compter d’un saut lorsque le facteur relatif est à moins de 1 % d’un entier ou de son inverse. Il conserve les volumes. Le désaccord de DD en novembre 2025 reste à part, car la série du modèle y est continue. Ce scénario sert à mesurer la sensibilité. Une vérification auprès de la source des opérations sur titres reste nécessaire avant de réécrire des données. KLAC, SBS et NVDA restent dans les univers US.

## B · Quels modèles sont exposés ?

Les lots historiques sont détaillés dans [les fenêtres par modèle](exposition.csv). Pour Oracle, le tableau compte les cibles dont le chemin traverse la date concernée et qui entrent dans les bornes temporelles d’entraînement ou de validation. Les fenêtres successives et les événements voisins se recouvrent. Pour LONG, les colonnes fit et validation indiquent la présence de la rupture dans les bornes du modèle, avec 1 pour oui et 0 pour non. Le [contrôle des résultats LONG](etiquettes_long.csv) recalcule séparément les rendements et les signes dans le lot actif.

- **Oracle H10 actif.** La dernière fenêtre commence le 8 janvier 2026, avec validation disponible au plus tard le 7 janvier. Les anomalies de mai et juin 2026 peuvent affecter les variables de prédiction et les résultats historiques. Elles sont postérieures à l’ajustement de cet Oracle. NVDA touche en revanche des fenêtres d’entraînement et de validation antérieures. Le désaccord de DD en novembre 2025 tombe en validation.
- **Per Symbol 2026.** Les anomalies de 2026 surviennent après la calibration. Les nouveaux prix modifient pourtant les scores via les variables quotidiennes. Pour NVDA, la reconstruction des fractionnements change neuf rendements d’entraînement, dont huit signes. Les mêmes dates se retrouvent dans le millésime 2027.
- **Per Symbol 2027.** Dans la période de calibration, DD compte huit rendements modifiés, dont cinq changements de signe. MLI en compte treize, dont trois signes. SBS en compte huit, sans changement de signe. Aucun modèle LONG KLAC 2027 ne figure dans le manifeste actif. Ces comparaisons portent sur les fenêtres archivées, avec les paramètres existants.

Le recalcul des amplitudes Oracle à dix séances modifie 81 chemins, dont 69 avec une cible exploitable. Parmi ceux-ci, 36 changent de classe. Le seuil relatif des 20 % les plus extrêmes fait aussi basculer 36 autres observations, soit 72 au total. Six concernent juillet 2021 et 66 les signaux d’avril à juin 2026. Ces 72 lignes ne sont pas toutes des exemples ayant servi à ajuster le modèle actif.

## C · Effet sur les prévisions et le classement

Le contrôle utilise les 199 séances disponibles du 2 janvier au 16 octobre 2026 dans E52. Les scores Oracle d’origine sont reproduits sur les 352 963 lignes archivées. Le classement PAPER exécuté hors ligne sur ces données avec le modèle actif conserve un top Oracle de 179 et 1 902 sélections LONG cumulées sans DD ni MLI. Les dates sans couverture E52 ne sont pas extrapolées.

| Scénario à modèles constants | Jours avec modification du top Oracle | Jours avec modification de B29 |
|:--|--:|--:|
| Retrait avant classement, scores d’origine | 30 | 9 |
| Retrait et recalcul des rangs entre titres dans les variables Oracle | 83 | 18 |
| Échelles harmonisées pour les scores LONG uniquement, Oracle inchangé | 0 | 13 |

Les lignes sont trois comparaisons séparées à l’archive. La première reproduit le principe du nouveau filtre PAPER. La seconde mesure la sensibilité à une autre population de référence. Sur les 352 565 lignes conservées, 29 675 scores Oracle varient de plus de 0,00000001. L’écart absolu moyen est de 0,018 point de probabilité, le maximum de 3,65 points. Il s’agit d’un test de normalisation à paramètres constants. Un réentraînement pourrait produire un résultat différent.

La troisième comparaison reproduit d’abord les 712 scores LONG disponibles sur les titres concernés, puis régénère leurs variables de prix. Le score de MLI varie jusqu’à **22,05 points** et cinq de ses six sélections B29 passent sous le seuil de 50 %. Pour DD, l’écart maximal atteint 17,94 points, pour SBS 5,50 et pour KLAC 2,30. SBS apparaît quatorze fois dans la sélection de référence. Aucun score LONG NVDA n’est disponible dans cet échantillon. Ce scénario ne recalcule pas les 173 variables Oracle avec des barres corrigées et ne mesure pas un changement des poids appris.

## D · Rejeu des 32 portefeuilles

Le rejeu reprend 5 000 USD par compte, 0,08 % de frais par côté et 1 505 séances du 4 janvier 2021 au 30 décembre 2026. Les 32 courbes de référence sont reproduites sur toutes les dates à moins de 0,0000001 USD. Les dernières listes de candidats sont datées du 16 octobre 2026. Le moteur laisse ensuite les positions se dénouer. Les prix intrajournaliers sont complétés par les prix quotidiens quand ils manquent. La comparaison porte sur les simulations historiques, hors ordres réels et hors état des comptes virtuels courants.

Le témoin comprend deux achats initiaux de DD et 27 de MLI, en comptant les différents comptes et sous-portefeuilles. Dans le scénario principal, on retire les deux titres des listes déjà formées avant les décisions des pilotes. Les autres scores restent fixes, les places libérées ne sont pas remplies par de nouveaux candidats. Les positions, la trésorerie et les décisions suivantes évoluent indépendamment. Les écarts incluent donc la suite des opérations, au-delà des achats supprimés.

| Compte | Référence | Sans DD et MLI | Écart | Rendement 2026 avant → après |
|:--|--:|--:|--:|--:|
| E114-A | 18 871,74 $ | 19 070,74 $ | +198,99 $ | +15,17 % → +16,39 % |
| E33 | 16 951,87 $ | 17 710,59 $ | +758,72 $ | −1,43 % → +2,98 % |
| E28-E26 | 16 828,89 $ | 17 639,99 $ | +811,10 $ | −2,21 % → +2,50 % |
| E113 | 17 254,98 $ | 17 411,09 $ | +156,10 $ | +12,41 % → +13,43 % |
| E53 | 13 743,92 $ | 15 226,88 $ | +1 482,96 $ | −0,18 % → +10,59 % |
| E28-B29 | 13 455,33 $ | 13 639,51 $ | +184,18 $ | −8,73 % → −7,48 % |
| E74-B5 | 11 814,77 $ | 11 461,64 $ | −353,13 $ | +34,63 % → +30,61 % |

Les écarts sont calculés avant arrondi. **17 comptes progressent, 7 reculent, 8 restent inchangés.** L’écart médian est de +27,72 USD. Les courbes sont identiques jusqu’à fin 2025. Les 32 stratégies partagent des signaux, elles ne constituent pas 32 expériences indépendantes. Cette comparaison rétrospective ne prédit pas un gain futur.

![Impact du retrait de DD et MLI sur les 32 comptes](impact.png)

### Contrôle complémentaire après identification de SBS et KLAC

Une troisième simulation bloque aussi les nouveaux achats de SBS à partir du signal du 7 mai 2026 et de KLAC à partir du 1er juin. Les titres restent dans les fichiers opérationnels. Ce contrôle ajoute un veto sur 60 achats initiaux de SBS et trois de KLAC constatés dans le scénario principal. Sept comptes progressent, 19 reculent et six sont inchangés par rapport au retrait de DD et MLI seul. E114-A passe de 19 070,74 à 17 711,90 USD. Ces résultats montrent la sensibilité à quelques titres. Ils ne permettent pas de conclure que les prix sont corrects. Priorité à la vérification des ajustements de SBS, KLAC et NVDA avant un nouvel entraînement.

## Reproduction et pièces de contrôle

Depuis la racine du dépôt avec les archives locales, exécuter les commandes suivantes. Le rejeu écrit ses sorties sous `artifacts/research/us_virtual30_2021_2026/e126`.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e126_audit
.\.venv\Scripts\python.exe -m scripts.research.us_e126_modeles
.\.venv\Scripts\python.exe -m scripts.research.us_e126_replay reference
.\.venv\Scripts\python.exe -m scripts.research.us_e126_replay retrait
.\.venv\Scripts\python.exe -m scripts.research.us_e126_replay extra
.\.venv\Scripts\python.exe -m scripts.research.us_e126_replay sensibilite
.\.venv\Scripts\python.exe -m scripts.research.us_e126_rapport
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e126_audit.py
```

[Lots](lots.csv) · [Divergences du lot actif](divergences_actives.csv) · [Détail des contrôles](ruptures.csv) · [Exposition des modèles](exposition.csv) · [Cibles Oracle](cibles_oracle.csv) · [Étiquettes LONG](etiquettes_long.csv) · [Scores Oracle](scores_oracle.csv) · [Scores LONG](scores_long.csv) · [Changements de sélection](classements.csv) · [32 portefeuilles](portefeuilles.csv) · [Achats](achats.csv) · [Courbes](courbes.csv) · [Empreintes des barres](barres.json) · [Empreintes du calcul](manifest.json)

Les CSV expriment les proportions en fractions décimales. Dans le tableau des portefeuilles, les colonnes suffixées `_dd` mesurent la plus forte baisse entre un sommet et un creux des valorisations de clôture.
