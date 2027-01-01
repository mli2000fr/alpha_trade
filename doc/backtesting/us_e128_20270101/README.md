# E128 · Les fractionnements faussent-ils le modèle US et les portefeuilles ?

**1er janvier 2027 · Conserver f84316 en exploitation.** Le candidat caa8e0 reste disponible pour la recherche. Six titres présentent des cours sur des échelles incompatibles autour de fractionnements documentés. Les deux simulations E127 partagent des cours suspects, dont ceux d’ATRO et de SNEX. Cette étude ne permet donc pas de désigner un meilleur modèle sur des cours entièrement réparés.

## Effet sur l’apprentissage

Sur une copie des prix, **31 exemples LONG changent de signe**, dont 30 pertes qui deviennent des gains et un gain qui devient une perte. Il s’agit du résultat théorique d’une position à dix séances, frais et stop inclus. Ces exemples servent à entraîner un modèle. Ils ne représentent ni 31 ordres passés ni une prévision de gain.

| Titre et publication | Actions après / avant | Première rupture en 2026 | Première cotation ajustée | Rendements LONG modifiés | Signes inversés |
|---|---:|---|---|---:|---:|
| [SNEX · StoneX](https://www.sec.gov/Archives/edgar/data/913760/000091376026000034/pressrelease-may2026_stock.htm) | 3 / 2 | 9 juin | 20 juillet | 16 | 5 |
| [MNST · Monster](https://investors.monsterbevcorp.com/news-releases/news-release-details/monster-beverage-reports-2026-third-quarter-financial-results) | 2 / 1 | 13 juillet | 11 août | 10 | 5 |
| [SFBS · ServisFirst](https://www.servisfirstbancshares.com/sec-filings/all-sec-filings/content/0001171843-26-007112/sfbs20260930_10q.htm) | 2 / 1 | 13 juillet | 21 août | 8 | 4 |
| [RUSHA · Rush](https://www.sec.gov/Archives/edgar/data/1012019/000143774926035599/rusha20260930_10q.htm) | 3 / 2 | 13 juillet | 1er septembre | 10 | 10 |
| [EMBJ · Embraer, ADS](https://embraer.com/media-center/en/?detail=33634-Embraer-Announces-Change-in-ADS-Ratio&mediatype=NEWS) | 4 / 1 | 9 novembre | 16 novembre | 9 | 6 |
| [SITM · SiTime](https://investor.sitime.com/financials/quarterly-results/default.aspx) | 3 / 1 | 30 novembre | 7 décembre | 2 | 1 |
| **Total** | | | | **55** | **31** |

La date de cotation est recoupée avec le retour du ratio brut / quotidien vers 1. Pour SFBS et RUSHA elle suit la distribution du soir. Sur SNEX, le ratio passe de 1 à 1,5 le 9 juin, revient à 1 le 22 juin et repasse à 1,5 le 13 juillet. Le 20 juillet, il revient normalement à 1. Diviser tout l’historique avant le 20 juillet corrigerait deux fois certaines séances.

Le test divise les prix antérieurs à la première rupture par le facteur indiqué, ainsi que ceux du 22 juin au 10 juillet inclus pour SNEX. Il garde les volumes, l’éligibilité des lignes et les autres titres inchangés. Les calculs utilisent les fonctions Oracle et Per Symbol du projet. Les amplitudes Oracle initiales des six titres et le classement binaire initial de 2026 sont reproduits avant comparaison. **78 amplitudes changent**. Le classement du jour étant relatif, 44 observations sortent du groupe des 20 % les plus mouvementées et 44 y entrent, sur 49 titres au total. Les fenêtres se chevauchent. Seuls les rendements de 2026 disponibles pour l’entraînement ultérieur sont concernés, sans réestimation des modèles.

[Contrôle des 14 dates](bornes.csv) · [Résultats par titre](cibles.csv) · [Rendements LONG](long.csv) · [Changements Oracle](oracle.csv)

## Effet sur les 32 portefeuilles

Le 9 juin, **ATRO** ouvre à 68,10 USD dans les données quotidiennes et à 85,33 USD en intrajournalier brut. La veille, la clôture quotidienne valait 84,32 USD. Huit portefeuilles du candidat, dont E74-B5, avaient acheté à 86,13 USD le 5 juin et sortent à 68,10 USD. La [distribution d’actions de classe B](https://infomemo.theocc.com/infomemos?number=59143#page=2) intervient le 15 juin. Le facteur observé de 1,253 nécessite un contrôle spécifique. Il serait imprudent de l’appliquer comme un fractionnement ordinaire.

Le 18 juin, **E80-D de la référence** achète SNEX à 89,77 USD alors que l’ouverture brute est de 134,66 USD. La vente du 6 juillet à 121,50 USD est sur l’autre échelle. Le gain comptabilisé de **852,06 USD** est donc artificiel. Le journal de la référence montre aussi trois portefeuilles exposés à ATRO. Une même position E83-A traverse deux ruptures et figure deux fois dans le détail.

[Positions de la référence](positions_reference.csv) · [Positions du candidat](positions_candidat.csv)

### Sensibilité à l’exclusion de nouvelles sélections

Rejeu E127 avec 5 000 USD le 4 janvier 2021 par compte et capital cumulé ensuite. Les trajectoires sont identiques au scénario initial jusqu’au 1er juin 2026 inclus. Les scores et listes initiales restent figés. À compter du premier signal suspect, le simulateur écarte le titre des listes, puis applique la gestion habituelle aux titres restants. Il conserve les positions déjà ouvertes. Le test comprend les six titres ci-dessus et cinq opérations complexes, ATRO et SPGI dès le 1er juin, AVB, CLBK et REZI dès le 13 juillet. Les deux exclusions de novembre n’ont aucun effet sur les ordres. Les 199 jours de signaux s’arrêtent le 16 octobre, la dernière vente intervient le 2 novembre. Les soldes et les ordres ont été rapprochés au centime.

| Lot | B29 en 2026, scénario initial | B29 avec exclusions | Comptes améliorés / dégradés / inchangés | Écart médian de rendement |
|---|---:|---:|---:|---:|
| [Référence f84316](portefeuilles_reference.csv) | −5,37 % | +3,41 % | 23 / 5 / 4 | +2,85 points |
| [Candidat caa8e0](portefeuilles_candidat.csv) | −9,55 % | −10,12 % | 10 / 22 / 0 | −1,11 point |

Avec exclusions, le candidat finit devant la référence pour 13 comptes sur 32 et subit un repli plus profond pour 25. **L’exclusion est rétrospective.** Elle change les achats suivants, les liquidités et la taille des positions. L’écart mesure la sensibilité du portefeuille à ces choix. Il ne chiffre pas le gain d’une correction de données et ne justifie pas une liste noire en exploitation.

## Couverture et limites

- Les 72 fichiers de cours du candidat sont contrôlés par empreinte. Les 1 786 titres correspondent à l’univers configuré. Sur les 3 117 019 lignes de 2020 à 2026, 2 844 244 ont une ouverture brute comparable (91,25 %). S’y ajoutent 1 238 099 lignes de préparation reconstituées depuis MySQL du 27 décembre 2016 à fin 2019, dont 1 055 467 comparables. Sur l’ensemble, **98 titres n’ont aucune ouverture brute comparable**. Le contrôle des sauts quotidiens reste disponible pour eux.
- L’ouverture brute provient de la première barre régulière Alpaca SIP à 9 h 30, heure de New York, sur cinq minutes puis sur une minute si nécessaire. Pour les données quotidiennes Alpaca, ce recoupement utilise le même fournisseur. Une différence d’ouverture isolée peut venir des règles de cotation. Le contrôle recherche une variation absolue du logarithme du quotient brut / quotidien supérieure à 0,05, avec deux observations stables de chaque côté (écart inférieur à 1,8 %), une veille disponible et une variation quotidienne en grande partie compensée. Les seuils sont exploratoires. Les petits ajustements et les anomalies d’une journée peuvent échapper au filtre.
- 3 112 transitions dépassent le seuil, y compris les fractionnements correctement pris en compte. 43 alertes sur 26 titres méritent examen, dont 19 avant 2020 et 24 sur 18 titres dans le lot. Les 750 grands sauts de prix (rapport supérieur ou égal à 1,4 ou inférieur ou égal à son inverse) incluent des mouvements de marché. Le fichier des sauts ajoute les alertes plus petites. Aucun OHLC incohérent selon le test de bornes. 6 125 volumes nuls ou négatifs et six lignes remplies sur toute la période. **KLAC, SBS et NVDA** ne déclenchent plus d’alerte sur les prix contrôlés.
- Sur 3 993 observations de 17 titres en 2026, les OHLC du candidat reproduisent les lignes prioritaires de `stock_bars_daily`. Dans `stock_bars`, 66 volumes et 27 lignes OHLC diffèrent au seuil de 0,00001 USD, avec un fournisseur différent. Le 14 août, AVB ouvre à 66,08 contre 184,55 USD. Les deux tables ne sont donc pas interchangeables. Les volumes ajustés restent à auditer avant toute écriture.

[Par titre](univers.csv) · [Sauts et alertes](sauts.csv) · [Transitions](transitions.csv) · [Écarts des deux tables](ecarts_tables.csv)

## Priorités avant le prochain entraînement

1. Préparer un correctif réversible des six titres vérifiés, avec contrôle du prix et du volume par source et par intervalle. Contrôler en priorité ATRO séparément. Vérifier la cohérence des données intrajournalières utilisées pour simuler les ordres.
2. Examiner les autres opérations selon leur nature, dont les scissions de [SPGI](https://investor.spglobal.com/mobility-global/default.aspx) et [REZI](https://investor.adiglobal.com/news/news-details/2026/Resideo-Board-of-Directors-Sets-Record-Date-and-Announces-Expected-Timing-for-Spin-off-of-ADI-Global-Distribution/default.aspx), la [fusion AVB](https://investors.avalonbay.com/sec-filings/all-sec-filings/content/0001104659-26-083113/tm2619865-1_defm14a.htm) et la [conversion CLBK](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-510). Vérifier LEG et les fins de série AMWD et THR. Le registre local ne contient que cinq fractionnements sur la période. Trois manquent de cours bruts pour vérification, DWAHY, TKOMY et TOELY. TOELY s’arrête le 16 septembre avant l’événement du 2 octobre.
3. Recalculer les indicateurs et les cibles après contrôle des corrections, puis rejouer les deux lots dans les mêmes conditions avant toute décision. E128 ne change ni les tables, ni la configuration, ni les modèles, ni les journaux E110. Aucune collecte externe EODHD.

## Reproduction locale

Depuis la racine du projet, avec l’environnement du projet, le lot caa8e0, MySQL local et les archives de simulation E127. Les fichiers intermédiaires sont sous `artifacts/research/us_e128_20270101`. Pour une autre photographie de la base, utiliser un nouveau dossier de travail vide afin de ne pas réutiliser les fragments en cache.

```powershell
python -m scripts.research.us_e128_sources extract actions context mirrors intraday warm
python -m scripts.research.us_e128_audit
python -m scripts.research.us_e128_labels
python -m scripts.research.us_e128_replay reference
python -m scripts.research.us_e128_replay candidat
python -m scripts.research.us_e128_replay compare
```
