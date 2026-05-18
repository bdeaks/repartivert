# 🌍 RépartiVert

[![Tests](https://github.com/phil/repartivert/actions/workflows/test.yml/badge.svg)](https://github.com/phil/repartivert/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Calcule ton empreinte carbone en 2 minutes, découvre comment la réduire.**

> *"Ce qui se mesure s'améliore. Ce qui s'améliore... sauve la planète."*

---

## 🎯 Pourquoi ?

Nous sommes en **2026**. L'Accord de Paris nous fixe un objectif : **2 tonnes CO₂e par personne et par an d'ici 2030**. Aujourd'hui, la moyenne française est de **8,9 tonnes**.

L'écart est immense — mais chaque geste compte. RépartiVert t'aide à :

1. **Comprendre** d'où vient ton empreinte carbone
2. **Mesurer** ton impact actuel
3. **Agir** avec des recommandations personnalisées

C'est un outil pédagogique, open source, basé sur les données officielles de l'**ADEME**.

---

## 🚀 Installation

```bash
# Cloner le dépôt
git clone https://github.com/phil/repartivert.git
cd repartivert

# Aucune dépendance externe ! (stdlib uniquement)
python repartivert.py
```

---

## 📖 Utilisation

### Mode interactif (recommandé)

```bash
python repartivert.py
```

L'outil te pose les questions une par une :

```text
═══  🚗  Transport ═══
Type de transport principal (voiture/train/velo/avion/bus/metro_tram) [voiture]:
  Km parcourus par semaine ? 200
  Motorisation (thermique/electrique/hybride) [thermique]:

═══  🍽️  Alimentation ═══
Régime alimentaire (vegan/vegetarien/omnivore_modere/omnivore/viande) [omnivore]:

═══  🏠  Logement ═══
Type de logement (appartement/maison) [appartement]:
  Surface (m²) ? 65

═══  💻  Numérique ═══
Consommation numérique (faible/moyen/eleve) [moyen]:
```

### Résultat

```text
═════════════════════════════════════════════
  📊  Ton empreinte carbone :  4.2 tonnes CO2e/an
═════════════════════════════════════════════

  🚗  Transport      :   1997 kg CO2e/an
  🍽️   Alimentation   :   1825 kg CO2e/an
  🏠  Logement       :   1625 kg CO2e/an
  💻  Numérique      :    350 kg CO2e/an
─────────────────────────────────────────────

📊  Moyenne française : 8.9 tonnes CO2e/an
🎯  Objectif 2030    : 2.0 tonnes CO2e/an (Accord de Paris)

📉  Tu es sous la moyenne française. Continue tes efforts !

─── 💡 Top 3 actions pour réduire ───
  1. ✅ Passer au train pour les trajets <500 km (—1.2t CO2e/an)
  2. ✅ Réduire la viande à 1x/semaine (—0.8t CO2e/an)
  3. ✅ Passer à un fournisseur d'électricité verte (—0.4t CO2e/an)

─────────────────────────────────────────────
  Données : ADEME — Base Empreinte®
  https://base-empreinte.ademe.fr/
─────────────────────────────────────────────
```

### Mode JSON

```bash
python repartivert.py --json
```

Produit une sortie JSON structurée, idéale pour intégration dans d'autres outils.

---

## 📊 Méthodologie

Les facteurs d'émission proviennent de la **[Base Empreinte® de l'ADEME](https://base-empreinte.ademe.fr/)**, la référence française pour les données carbone.

| Catégorie | Source |
|-----------|--------|
| 🚗 Transport | ADEME — Base Empreinte® — facteurs km |
| 🍽️ Alimentation | ADEME — études alimentation (kg CO₂e/jour) |
| 🏠 Logement | ADEME — bilan GES résidentiel (kg CO₂e/m²/an) |
| 💻 Numérique | ADEME — rapport environnement du numérique |

### Limites

- Les calculs sont des **ordres de grandeur**, pas une mesure exacte
- Les évaluations tiennent compte de la consommation directe uniquement
- Les variations individuelles (climat, âge du logement, etc.) ne sont pas modélisées

---

## 🧪 Tests

```bash
python -m pytest tests/ -v
```

```text
collected 15 items
test_repartivert.py::TestFacteursEmission::test_facteurs_contient_cles_requises PASSED
test_repartivert.py::TestFacteursEmission::test_transport_contient_modes PASSED
...
```

---

## 🤝 Contribuer

Les contributions sont les bienvenues !

1. **Fork** le projet
2. Crée une branche (`git checkout -b feature/ma-idee`)
3. **Commit** tes changements (`git commit -m 'feat: ajoute X'`)
4. **Push** (`git push origin feature/ma-idee`)
5. Ouvre une **Pull Request**

Voir le fichier [CONTRIBUTING](CONTRIBUTING.md) pour les détails.

### Idées d'amélioration

- ✅ Ajout de l'impact des biens de consommation
- ✅ Comparaison avec d'autres pays
- ✅ Mode « famille » (calcul pour plusieurs personnes)
- ✅ Export PDF
- ✅ Visualisation graphique (barres)

---

## 📄 Licence

MIT — voir le fichier [LICENSE](LICENSE).

---

## 🌱 Une question ? Une idée ?

Ouvre une [issue](https://github.com/phil/repartivert/issues) ou viens en parler sur le repo !

**RépartiVert** — *parce que la transition commence par la prise de conscience.*
