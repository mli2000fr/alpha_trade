# E114 · La règle de corrélation d’E113 aide-t-elle d’autres stratégies ?

**E114-A, qui applique la règle à E33, termine avec le capital le plus élevé, 18 872 $ pour 5 000 $ au départ.** Son avance sur E33 se forme en 2026. **E114-D est la seule à remplir les deux critères prévus** face au témoin à exposition comparable. Son résultat en 2026 reste inférieur à celui d’E105-B.

[Comparer les courbes et les baisses des cinq scénarios](comparaison.html)

![Rejeu des quatre variantes, de leurs stratégies d’origine et des étalons fixes](comparaison.png)

## Ce qui a changé

Pour chaque stratégie, les achats proposés, l’ordre de priorité et les règles de sortie habituelles sont conservés. Quand la corrélation du Top 10 B29 ne progresse pas, le compte réduit de moitié le budget des nouvelles entrées. Le signal est celui d’[E113](../us_e113_correlation_20261231/README.md) pour les quatre variantes, y compris si elles achètent d’autres titres que B29. Les 1 454 décisions de taille ont été vérifiées à l’identique. La règle ne force aucune vente.

Chaque compte gère ses liquidités, ses positions et ses protections. Les arrondis en actions entières peuvent modifier les achats exécutés. Le [protocole](protocole.md) compare chaque variante à sa stratégie d’origine puis à un budget constant choisi uniquement pour obtenir une part moyenne investie comparable.

## Rejeu continu de janvier 2021 à décembre 2026

| Variante | Stratégie d’origine | Capital d’origine | Capital avec règle | Repli d’origine | Repli avec règle | 2026 d’origine | 2026 avec règle |
|:--|:--|--:|--:|--:|--:|--:|--:|
| A | E33 | 16 952 $ | **18 872 $** | −22,77 % | **−17,79 %** | −1,43 % | **+15,17 %** |
| B | E37 | 11 044 $ | 12 935 $ | −30,69 % | −29,96 % | −2,68 % | +9,90 % |
| C | E74-B5 | 11 815 $ | 12 319 $ | −23,96 % | −20,77 % | +34,63 % | +25,41 % |
| D | E105-B | 8 614 $ | 9 443 $ | −23,64 % | −19,21 % | +12,54 % | +1,53 % |

Les quatre variantes dépassent leur stratégie d’origine et réduisent sa plus forte baisse entre un sommet et une clôture ultérieure. Elles investissent aussi une plus petite part de leur capital. Il faut donc regarder le contrôle à exposition comparable.

| Variante | Part investie | Budget fixe retenu | Part investie du témoin | Solde du témoin | Repli du témoin | Avance de la variante | Double critère |
|:--|--:|--:|--:|--:|--:|--:|:--|
| A | 44,48 % | 78 % | 44,66 % | 13 252 $ | −17,72 % | +5 620 $ | Non |
| B | 50,43 % | 78 % | 50,70 % | 9 710 $ | −25,15 % | +3 225 $ | Non |
| C | 47,43 % | 77 % | 47,50 % | 10 737 $ | −19,25 % | +1 583 $ | Non |
| D | 46,20 % | 78 % | 46,29 % | 7 700 $ | −19,60 % | +1 742 $ | **Oui** |

Les montants et pourcentages sont arrondis après calcul. E114-A manque le critère de repli de 0,064 point. E114-D améliore le repli de 0,386 point et termine avec davantage de capital. Le critère reste celui annoncé avant le rejeu, même quand les écarts sont faibles.

## Pourquoi rester prudent

- **E114-A** termine 2025 à 16 386 $, contre 17 197 $ pour E33. Elle passe devant en 2026 et termine avec 1 920 $ d’avance. Son résultat dépend donc de l’année qui a motivé la découverte du signal. E114-A conserve les vingt plus grands gagnants d’E33, mais les gains correspondants baissent de 12 304 $ à 10 460 $.
- **E114-B** dépasse E37 de 1 891 $. Sa baisse maximale approche encore 30 %. Elle dépasse celle du témoin constant de 4,81 points.
- **E114-C** améliore le capital final de 505 $, mais abandonne environ neuf points de rendement en 2026. E74-B5 bénéficiait déjà de cette période.
- **E114-D** satisfait le double critère dans quatre scénarios sur cinq, sauf avec frais augmentés. Son avantage face à sa stratégie d’origine disparaît pour les nouveaux départs en 2024 et en 2026. Elle conserve 19 des 20 plus grands gagnants d’E105-B. Les variantes B et C conservent les vingt.

## Contrôles de sensibilité

Chaque cellule donne le solde de la stratégie d’origine puis celui de sa variante. Un nouveau départ recrée les comptes et les pilotes avec 5 000 $ chacun. Le signal de corrélation continue d’utiliser les observations disponibles avant le démarrage.

| Scénario | E33 → A | E37 → B | E74-B5 → C | E105-B → D |
|:--|--:|--:|--:|--:|
| Frais de 0,18 % par côté | 12 698 → 15 687 $ | 7 944 → 10 302 $ | 8 649 → 9 431 $ | 6 719 → 7 748 $ |
| Cours journaliers seuls | 16 209 → 18 144 $ | 11 317 → 13 124 $ | 11 619 → 12 271 $ | 8 694 → 9 340 $ |
| Départ en 2024 | 10 537 → 11 649 $ | 5 866 → 6 603 $ | 7 345 → 7 674 $ | 6 597 → 6 565 $ |
| Départ en 2026 | 5 832 → 6 340 $ | 5 346 → 6 071 $ | 6 635 → 6 275 $ | 6 229 → 6 102 $ |

Les cinq scénarios partagent une grande partie des mêmes données. Le budget fixe est choisi rétrospectivement parmi 51 tailles sur la seule exposition moyenne. Les dates précises d’exposition et le niveau de risque peuvent différer.

**Décision de recherche.** Conserver A et D comme résultats exploratoires. Surveiller d’abord E113 dans la [validation prospective à 31](../us_e110_robustesse_20261230/validation_31.md). Aucune variante E114 n’a été ajoutée à ce groupe. Éviter de régler les fenêtres ou le seuil de réduction sur ces mêmes années.

## Contrôles et reproduction

Le moteur reprend les conventions du [rejeu des 30 comptes](../us_virtual30_2021_2026/README.md). Cinq positions maximum, exécutions en actions entières, ordre minimal de 50 $, frais de 0,08 % par côté hors scénario de frais augmentés et protections habituelles. La dernière sélection est celle du 16 octobre 2026, faute de couverture suffisante ensuite. Les positions sont soldées au plus tard le 2 novembre. Les dividendes et historiques intrajournaliers sont partiels, l’univers a été reconstitué. Les courbes quotidiennes des quatre témoins d’origine concordent à 0,0000001 $ près avec les archives pour les scénarios principal, frais augmentés et cours journaliers. Les quantités, positions finales, frais et soldes sont contrôlés dans chaque scénario.

Depuis la racine du projet, avec les archives d’E113 et du rejeu initial présentes, exécuter les deux modules suivants.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e114_correlation
.\.venv\Scripts\python.exe -m scripts.research.us_e114_rapport
```

[Protocole](protocole.md) · [Bilans par compte](bilan.csv) · [Écarts et critères](ecarts.csv) · [Courbes](courbes.csv) · [Ordres](ordres.csv) · [Grands gagnants](grands_gagnants.csv) · [Expositions](expositions.csv) · [Empreintes](manifest.json)

Les CSV expriment les rendements en fractions décimales. Dans le bilan, la valeur `rule` désigne la règle variable. La colonne `avantage_repli_sur_fixe` est positive quand la variante perd moins depuis son sommet que le témoin fixe.
