# E6 prospectif — Fusion B29 + IV du 23 décembre 2026

**Statut initial.** Protocole gelé le 22 décembre 2026, tâche Windows installée et exécution de contrôle terminée avec code 0. Cohorte de **60 séances NYSE du 23 décembre 2026 au 22 mars 2027**. Chaque compte expérimental démarre avec 4 000 USD en espèces. Les comptes sont comparés à 8 et à 18 points de base de frais par côté. Le profil actif de référence est le lot `model-factory-20261213163023-2320eb`, profil `q051_p2_p4_v1`.

La validation prend la suite du [replay E6](us_e6_complementarity_20261222/README.md). Ce replay avait utilisé le lot B29 précédent et des tailles fixes identiques. La nouvelle cohorte teste aussi les véritables cibles P2 + P4 virtuelles liées au pilote de 100 000 USD, avec protection mixte propre au compte.

## Portefeuilles

| Portefeuille | Entrées | Taille et protection |
|---|---|---|
| B29-E6 | Les dix candidats B29 avant pilote, classés selon b_rank | 20 % maximum, fixe |
| IV-E6 | Les vingt premiers IV faible + repli du détecteur LONG matin | 20 % maximum, fixe |
| FUSION-E6 | Alternance des deux listes B29 et IV | 20 % maximum, fixe |
| B29-P2-P4 | Les cibles P2 + P4 du journal virtuel | Poids cibles P2/P4 |
| B29-P2-P4-MIXED | Les mêmes cibles | Poids P2/P4 et protection mixte propre au compte |
| IV-MIXED | Les vingt premiers IV + repli | 20 % maximum et protection mixte propre au compte |
| FUSION-P2-P4-MIXED | Alternance des cibles P2/P4 et du classement IV + repli | Poids P2/P4 pour B29, 20 % maximum pour IV et protection mixte propre au compte |

La comparaison principale porte sur **FUSION-P2-P4-MIXED** face à B29-P2-P4-MIXED et IV-MIXED. IV-E6 sert également de référence de recherche, comme dans E6 historique. Les sept profils sont simulés indépendamment aux deux tarifs, soit quatorze livres. Chaque livre conserve cinq places maximum, un stop initial de 5 % arrondi au cent, la sortie à l'ouverture de la onzième séance, les quantités entières, les frais et les exclusions du moteur Book. Une position déjà présente avant les sorties ordinaires ne peut pas être rouverte immédiatement le même jour. Les positions et états de protection des livres sont indépendants.

Les listes fusionnées alternent les candidats dans leur ordre d'origine. Le premier détecteur alterne à chaque séance de la cohorte, y compris les abstentions. Un même titre prend une seule place. En cas d'accord, son poids P2/P4 prévaut pour la fusion avec protection. Les cibles P2/P4 sont celles du guide de 100 000 USD, dont les propres places peuvent être occupées. Une sélection B29 de dix candidats peut ainsi correspondre à zéro cible P2/P4.

## Sources et gel avant ouverture

Les trois reçus sont enregistrés séparément. Le code de capture fonctionne même si une valorisation antérieure reste suspendue.

- **B29** — dernière sélection de l'étape 10 achevée et scellée, datée de la séance précédente, modèle et profil exigés, empreintes du rapport et du Parquet vérifiées. Candidats avant pilote, maximum dix, dans l'ordre b_rank.
- **P2/P4** — journal virtuel de 100 000 USD et journal de signaux P2, datés de la même séance, empreintes de filiation, du lot, de l'espérance, des poids P2 et ensemble de candidats contrôlés.
- **IV + repli** — uniquement le répertoire prospectif du détecteur LONG matin, coupure 06 h 10 Paris, rapport et scores produits avant l'ouverture. Top20 du rang conjoint IV et repli. La validité du top20 est indépendante du seuil de score du détecteur complet. Une couverture IV insuffisante produit une abstention explicite.

À l'ouverture, un reçu absent devient `NO_PREOPEN_SNAPSHOT`. Les autres sources déjà figées restent exploitables. Aucun classement d'une séance passée n'est reconstitué. Une abstention de couverture IV et une liste P2/P4 vide sont distinguées d'une capture manquée.

Les reçus sont gelés avec empreinte interne. Les barres et actions sur titres reçues après la clôture sont archivées avec les empreintes des trois reçus. Les livres sont recalculés depuis ce registre à chaque passage, ce qui empêche le cumul en double. Une modification de modèle ou de code scellé exige une nouvelle cohorte explicite.

Le contrôle des documents effectivement publiés avant le 22 décembre confirme dix candidats B29 et aucune cible P2/P4, ainsi qu'une abstention IV liée à la séance manquante du 18 décembre. Il s'agit d'un contrôle de lecteur, extérieur aux 60 séances E6.

## Données de valorisation

Le collecteur réutilise le lecteur historique SIP cinq minutes et les opérations sur titres de P5, auprès d'Alpaca. La première ouverture régulière disponible dans la grille permet un achat. Le franchissement du stop à l'ouverture est simulé au prix constaté. Le franchissement pendant une bougie est simulé au seuil, sauf gap à l'ouverture de la bougie. Les dividendes en espèces sont comptabilisés au détachement et réglés à leur date de paiement, selon le montant publié, hors fiscalité individuelle et retenues éventuelles.

Les trous de cotation restent comptabilisés. L'absence de prix d'ouverture d'un titre déjà détenu ou de SPY suspend la valorisation et permet la reprise ultérieure. Les opérations sur titres complexes d'un titre détenu et les discontinuités d'ouverture supérieures à 45 % demandent une qualification. Les positions ouvertes en fin de cohorte sont valorisées à leur dernière clôture. Les rendements et reculs restent des mesures simulées. Les livres utilisent les cibles virtuelles, sans soumettre d'ordre.

## Planification et consultation

La tâche `AlphaTrade-E6-Forward-20261223` utilise le Python local du projet E:\projets. Cinq passages quotidiens en heure de Paris sont prévus jusqu'au 30 mars pour permettre la capture et la reprise de valorisations.

| Heure | Fonction |
|---|---|
| 06 h 25 | Acquisition après le détecteur LONG du matin et le batch nocturne |
| 06 h 55 | Reprise après le premier passage du matin |
| 11 h 20 | Reprise des sources en retard |
| 14 h 10 | Dernier passage prévu avant ouverture, y compris la différence de changement d'heure US/Europe |
| 22 h 50 | Valorisation après clôture régulière |

La tâche utilise la session utilisateur Windows interactive. Le PC doit être allumé lors d'un passage préouverture pour qu'une source puisse être gelée. Le calendrier vérifie les jours de bourse et heures réelles de marché.

Dans l'IHM, ouvrir **Analyse & Recherche → Détecteur LONG US → E6 — Fusion B29 + IV · suivi prospectif**. Le bloc affiche le statut, le nombre de séances, les abstentions et sources manquées, les sept profils au tarif choisi et les courbes téléchargables dès la première valorisation.

Le dernier lancement manuel de contrôle a réussi le 22 décembre à 21 h 00 Paris. Le statut est `WAITING_FOR_WINDOW`, séance attendue du 23 décembre, 0/60 valorisation. Le prochain passage planifié est le 23 décembre à 06 h 25. Cette situation est normale avant le démarrage.

Commandes de consultation et gestion, depuis la racine du dépôt.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e6_forward
Get-ScheduledTaskInfo -TaskName 'AlphaTrade-E6-Forward-20261223'
```

Désactiver la tâche Windows permet de suspendre l'étude automatique. Les fichiers gelés restent conservés. Une relance ne décale pas la fenêtre de validation. Le [script d'installation](../../scripts/windows/install_us_e6_forward_task.ps1) permet de réinstaller E6 avec le même calendrier.

## Critères d'évaluation fixés avant la première séance

- Mesure principale — écart moyen des rendements journaliers nets de FUSION-P2-P4-MIXED face à B29-P2-P4-MIXED et IV-MIXED, à 8 et 18 pb, sur les séances de la cohorte. IV-E6 fournit une référence complémentaire.
- Bilan de couverture — publier séances valorisées, sources manquées par provenance, abstentions IV, cibles P2/P4 vides, séances communes éligibles, observations de prix incomplètes et positions ouvertes. Publier les mêmes écarts descriptifs sur les jours de sources communes disponibles, en conservant la trajectoire entière des livres.
- Critères de recherche — rendement net supérieur aux références aux deux tarifs, drawdown intraday d'amplitude inférieure à 30 % et dégradation d'au plus deux points face à chaque référence principale, capture des grandes hausses et contrôle des frais et de l'exposition. L'effet excédentaire doit résister aux différences de nombre de campagnes.
- Bilan après 60 séances — si moins de 50 séances communes éligibles, signaler information insuffisante. Comparer les rendements journaliers appariés par bootstrap en blocs de 5, 10 et 20 séances. Toute éventuelle promotion est une décision ultérieure, idéalement après une validation sur 252 séances avec suffisamment de décisions distinctes.

## Artefacts

[Protocole](../../artifacts/research/us_e6_forward/20261223-v1/protocol.json) · [Bilan](../../artifacts/research/us_e6_forward/20261223-v1/summary.json) · [État de dernière exécution](../../artifacts/research/us_e6_forward/20261223-v1/status.json) · [Journal](../../artifacts/research/us_e6_forward/20261223-v1/run.log) · [Runner](../../scripts/research/us_e6_forward.py) · [Tests](../../tests/test_us_e6_forward.py).

Les fichiers daily.csv, sessions.csv et orders.csv apparaîtront après les premières valorisations et exécutions simulées. Les 27 tests ciblés E6, P5, LONG et Book passent. Le bloc IHM a été exécuté avec le test Streamlit, table de suivi présente et aucune exception.

