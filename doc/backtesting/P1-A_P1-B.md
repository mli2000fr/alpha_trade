Les deux stratégies **P1-A et P1-B reposent exactement sur les mêmes modèles et la même sélection de titres**. Leur différence intervient au moment de déterminer le montant à investir dans chaque titre.

## 1. Schéma global du parcours

```
Univers tradable — 1 790 titres
              │
              ▼
      Oracle Extreme H10
       TOP 10 % — 179 titres
              │
              ▼
    Modèle per-symbol LONG — B
        29 variables par titre
    Score > 0,50 et AUC ≥ 0,50
              │
              ▼
         TOP 10 LONG
              │
              ▼
   Reclassement par espérance
          de gain net
              │
              ▼
     Reclassement T3 selon
    le risque du portefeuille
              │
              ▼
      Portefeuille pilote
    5 positions simultanées max
              │
      ┌───────┴────────┐
      ▼                ▼
    P1-A             P1-B
 Recul intraday   Trois risques
  20 séances       combinés
      │                │
      ▼                ▼
 Taille 70–100 %  Taille 50–100 %
      │                │
      └───────┬────────┘
              ▼
    Achat à l'ouverture J+1
              │
              ▼
     SL 5 % — sans TP
        Sans trailing
     Sortie ouverture H11
```

## 2. Étape 1 — Oracle Extreme parcours H10

L'objectif est d'identifier les titres susceptibles de connaître les mouvements les plus importants pendant les dix prochaines séances.

| Paramètre | Configuration |
|---|---|
| Univers | 1 790 titres |
| Horizon | H10 |
| Variables | 173 |
| Cible | Amplitude maximale haussière ou baissière entre J+1 et J+10 |
| Sélection | TOP 10 % |
| Titres présélectionnés | 179 avant contrôle de disponibilité |
| Entraînement | Un millésime par année |

Oracle identifie le potentiel de mouvement. La direction est déterminée dans les étapes suivantes.

## 3. Étape 2 — Modèle per-symbol LONG, profil B

Chaque titre dispose de son propre modèle directionnel lorsqu'un entraînement valide est disponible.

Le profil B utilise **29 variables**.

- Les 24 variables techniques du modèle Q051 initial.
- Cinq variables supplémentaires sur la volatilité inhabituelle.

| Variable supplémentaire | Utilité |
|---|---|
| `rolling_volatility_60` | Volatilité sur 60 séances |
| `rolling_volatility_120` | Volatilité sur 120 séances |
| `rolling_volatility_20_zscore` | Écart à la volatilité habituelle sur 20 séances |
| `rolling_volatility_60_zscore` | Idem sur 60 séances |
| `rolling_volatility_120_zscore` | Idem sur 120 séances |

Le modèle cherche à identifier les opérations LONG susceptibles de terminer bénéficiaires en tenant compte du SL5 %, des frais et de la sortie H11.

### Conditions de sélection

- Score LONG strictement supérieur à **0,50**.
- AUC de calibration du titre supérieure ou égale à **0,50**.
- Classement décroissant du score LONG.
- Conservation des **10 premiers maximum**.

## 4. Étape 3 — Reclassement par espérance de gain

C'est une étape supplémentaire par rapport au profil B initial.

On utilise trois modèles LightGBM communs aux titres, entraînés sur les anciennes présélections Oracle hors échantillon.

| Modèle | Prédiction |
|---|---|
| Modèle 1 | Probabilité que l'opération soit gagnante |
| Modèle 2 | Gain moyen si l'opération est gagnante |
| Modèle 3 | Perte moyenne si l'opération est perdante |

Chaque modèle utilise **30 variables**, soit les 29 variables de B et le rang Oracle.

L'espérance nette est calculée ainsi.

\[
E=P_{\text{gain}}\times Gain_{\text{moyen}}
-(1-P_{\text{gain}})\times Perte_{\text{moyenne}}
\]

Exemple fictif.

| Titre | Probabilité gagnante | Gain moyen | Perte moyenne | Espérance |
|---|---:|---:|---:|---:|
| A | 60 % | 5 % | 5 % | +1,00 % |
| B | 40 % | 15 % | 5 % | **+3,00 %** |
| C | 35 % | 8 % | 5 % | −0,45 % |

Le titre B devient prioritaire malgré sa probabilité de réussite inférieure.

Les espérances négatives restent disponibles en fin de classement. Aucun filtre d'exclusion supplémentaire sur l'espérance n'est appliqué.

## 5. Étape 4 — Reclassement T3

T3 prend en compte les titres déjà détenus dans le portefeuille pilote.

Pour chaque candidat, il analyse les **60 dernières séances** et estime l'augmentation du risque baissier du portefeuille provoquée par l'ajout d'une position de 20 %.

Il privilégie les espérances positives qui apportent le plus de rendement estimé par unité de risque baissier supplémentaire.

\[
Score_{T3} =
\frac{\text{Espérance nette}}
{\text{Risque baissier marginal}}
\]

Si un titre à espérance positive réduit le risque baissier du portefeuille, il devient prioritaire.

Exemple simplifié.

| Titre | Espérance | Risque supplémentaire | Score T3 |
|---|---:|---:|---:|
| A | +3 % | 4 % | 0,75 |
| B | +2 % | 1 % | **2,00** |
| C | +4 % | 8 % | 0,50 |

Le titre B passe en premier.

**T3 intègre donc déjà indirectement la dépendance entre les mouvements des titres.** Il n'applique toutefois pas de plafond explicite de corrélation.

## 6. Étape 5 — Portefeuille pilote

C'est le mécanisme que nous avons ajouté pour stabiliser les résultats face aux différences de capital.

Un portefeuille virtuel de 100 000 $ sert de référence commune.

| Paramètre | Valeur |
|---|---:|
| Capital virtuel | 100 000 $ |
| Positions simultanées maximales | 5 |
| Poids maximal par titre | 20 % |
| Minimum d'une nouvelle position du pilote | 5 % |
| Exposition maximale à l'achat | 100 % |
| Quantités du pilote | Fractionnées |
| Quantités du compte simulé | Entières |

Le pilote détermine les titres à acheter et leur poids cible.

Chaque compte reproduit ensuite ses décisions selon son propre capital disponible.

**Attention, cinq positions simultanées ne signifient pas cinq achats chaque jour.** Si quatre positions sont déjà détenues, il reste au maximum une place.

Sur le backtest complet, le pilote a généré **1 066 décisions d'achat**.

---

## 7. Étape 6A — Protection P1-A

### Recul intraday sur 20 séances

Pour chaque titre sélectionné, on examine les vingt dernières séances terminées.

Chaque jour, on calcule le recul entre le prix d'ouverture et le prix le plus bas.

\[
Recul_j=\frac{Low_j}{Open_j}-1
\]

Exemple fictif.

| Séance | Ouverture | Plus bas | Recul |
|---|---:|---:|---:|
| J−3 | 100 $ | 98 $ | −2 % |
| J−2 | 102 $ | 96 $ | −5,88 % |
| J−1 | 101 $ | 100 $ | −0,99 % |
| J | 103 $ | 99 $ | −3,88 % |

On calcule ensuite la moyenne quadratique de ces reculs sur 20 séances. Cette méthode donne davantage de poids aux fortes baisses.

Le risque est comparé aux risques observés sur les achats précédents du pilote pendant les 252 dernières séances.

### Calcul du montant

\[
Coefficient_{P1-A}=1-0,30\times Percentile_{\text{risque}}
\]

| Percentile de risque | Taille appliquée | Achat pour une cible de 800 $ |
|---|---:|---:|
| 0 % | 100 % | 800 $ |
| 25 % | 92,5 % | 740 $ |
| 50 % | 85 % | 680 $ |
| 75 % | 77,5 % | 620 $ |
| 100 % | 70 % | 560 $ |

P1-A cherche à réduire l'exposition aux titres qui ont tendance à fortement reculer après l'ouverture.

## 8. Étape 6B — Protection P1-B

P1-B utilise trois mesures complémentaires.

| Indicateur | Historique | Risque mesuré |
|---|---:|---|
| Volatilité baissière | 20 séances | Baisses entre deux clôtures |
| Gap baissier | 60 séances | Baisses entre la clôture et l'ouverture suivante |
| Recul intraday | 20 séances | Baisses entre l'ouverture et le plus bas |

Pour chaque indicateur, on calcule la moyenne quadratique des variations négatives. Les variations positives comptent pour zéro.

Les trois mesures sont ensuite combinées à poids égaux.

\[
Risque_{P1-B}=
\frac{Risque_{baissier}+Risque_{gap}+Risque_{intraday}}{3}
\]

Le résultat est également comparé aux achats historiques du pilote sur 252 séances.

### Calcul du montant

\[
Coefficient_{P1-B}=1-0,50\times Percentile_{\text{risque}}
\]

| Percentile de risque | Taille appliquée | Achat pour une cible de 800 $ |
|---|---:|---:|
| 0 % | 100 % | 800 $ |
| 25 % | 87,5 % | 700 $ |
| 50 % | 75 % | 600 $ |
| 75 % | 62,5 % | 500 $ |
| 100 % | 50 % | 400 $ |

P1-B est donc plus défensif.

Pour les deux variantes, tant que l'historique du pilote contient moins de 60 achats comparables, le coefficient est fixé à 75 %.

## 9. Exemple réel extrait de nos backtests

Voici quelques achats effectivement simulés sur les comptes démarrant à 4 000 $.

| Date d'achat | Titre | Prix | Coefficient P1-A | Quantité P1-A | Coefficient P1-B | Quantité P1-B |
|---|---|---:|---:|---:|---:|---:|
| 03/01/2025 | NTGR | 27,25 $ | 71,85 % | 43 | 76,97 % | 44 |
| 03/01/2025 | VSEC | 93,36 $ | 72,19 % | 11 | 65,45 % | 10 |
| 06/01/2025 | ZLAB | 25,06 $ | 94,41 % | 62 | 75,99 % | 48 |
| 06/01/2025 | CALX | 36,18 $ | 93,39 % | 42 | 97,74 % | 42 |
| 22/01/2025 | GPRK | 9,99 $ | 74,24 % | 126 | 61,02 % | 98 |

Les capitaux des deux comptes ont déjà évolué différemment à ces dates, ce qui explique également certaines différences de quantité.

## 10. Étape 7 — Exécution et sortie

Les règles suivantes sont communes aux deux variantes.

| Paramètre | Configuration |
|---|---|
| Direction | LONG uniquement |
| Entrée | Ouverture J+1 |
| Confirmation 5 minutes | Désactivée |
| Position initiale | Complète après ajustement P1 |
| Renforcement Winner | Désactivé |
| Stop loss | **5 %** |
| Take profit | Aucun |
| Trailing stop | Aucun |
| Horizon | 10 séances |
| Sortie temporelle | Ouverture de la 11ᵉ séance |
| Montant minimal réel simulé | 50 $ |
| Actions fractionnées du compte | Non |
| Entrées par titre | Maximum 10 sur 90 jours calendaires |
| Trois pertes consécutives sur un titre | Exclusion pendant 90 jours |
| Frais | 0,08 % par achat et par vente |
| Financement | 6,5 % annualisés sur les soldes négatifs |
| Valorisation et contrôle du SL | Bougies cinq minutes avec repli journalier |

### Mécanismes supplémentaires

| Mécanisme | P1-A | P1-B |
|---|:---:|:---:|
| Oracle H10 | ✅ | ✅ |
| Per-symbol B | ✅ | ✅ |
| Reclassement par espérance | ✅ | ✅ |
| Reclassement T3 | ✅ | ✅ |
| Portefeuille pilote | ✅ | ✅ |
| Anti-SL | ❌ | ❌ |
| GPT / DeepSeek | ❌ | ❌ |
| CALL/PUT + OI | ❌ | ❌ |
| Consensus | ❌ | ❌ |
| Régime SPY | ❌ | ❌ |
| Budget global Vol20 | ❌ | ❌ |
| B4/DD15 | ❌ | ❌ |
| Plafond sectoriel supplémentaire | ❌ | ❌ |
| Protection individuelle P1 | ✅ | ✅ |

## 11. Comparaison finale

Sur la période du 4 janvier 2021 au 1er octobre 2026.

| Indicateur | P1-A | P1-B |
|---|---:|---:|
| Capital initial | 4 000 $ | 4 000 $ |
| Capital final | 13 259,82 $ | 11 534,43 $ |
| Rendement | **+231,50 %** | +188,36 % |
| DD maximal | −27,33 % | **−23,39 %** |
| Taux gagnant | 36,98 % | 36,99 % |
| Exposition moyenne | 73,23 % | 64,42 % |
| Rendement médian sur 45 capitaux | **+228,19 %** | +186,92 % |
| Pire DD sur 45 capitaux | −29,06 % | **−25,96 %** |
| Pire DD avec frais augmentés à 0,18 % | −32,57 % | **−29,23 %** |

**Mon avis** est que P1-A constitue une bonne base expérimentale pour poursuivre la recherche de performance, tandis que P1-B présente une meilleure résistance aux conditions défavorables.

Les deux utilisent les mêmes modèles entraînés. Le passage de P1-A à P1-B ne nécessite donc **aucun réentraînement**.

Ces deux parcours sont actuellement expérimentaux et ne sont pas raccordés au batch quotidien `us_pipeline`.

[Documentation complète P1](F:/projets/doc/backtesting/us_t3_p1_risk_20261213.md) · [Portefeuille pilote](F:/projets/doc/backtesting/us_capital_stability_20261213.md) · [Reclassement T3](F:/projets/doc/backtesting/us_b_marginal_20261213.md)
