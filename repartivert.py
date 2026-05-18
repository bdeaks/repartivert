#!/usr/bin/env python3
"""
RépartiVert — Calculateur d'empreinte carbone individuelle (CLI)

Basé sur les facteurs d'émission de l'ADEME (Base Empreinte®).
https://base-empreinte.ademe.fr/

Usage:
    python repartivert.py          # Mode interactif
    python repartivert.py --json   # Mode interactif, sortie JSON
"""

import json
import os
import sys
from pathlib import Path

# ── données ──────────────────────────────────────────────────────────────

DATA_DIR = Path(__file__).resolve().parent / "data"
FACTEURS_PATH = DATA_DIR / "facteurs_emission.json"

with open(FACTEURS_PATH, encoding="utf-8") as f:
    FACTEURS = json.load(f)


# ── helpers ──────────────────────────────────────────────────────────────

def _input_choice(prompt: str, choices: list, default: str = None) -> str:
    """Demande un choix parmi une liste, en boucle jusqu'à réponse valide."""
    options = "/".join(c.upper() if c == default else c for c in choices)
    full_prompt = f"{prompt} ({options}) "
    while True:
        val = input(full_prompt).strip().lower()
        if not val and default:
            return default
        if val in choices:
            return val
        print(f"❌ Choix invalide. Options : {', '.join(choices)}")


def _input_float(prompt: str, min_v: float = 0, default: float = None) -> float:
    """Demande un nombre flottant."""
    while True:
        val = input(prompt).strip()
        if not val and default is not None:
            return default
        try:
            n = float(val)
            if n >= min_v:
                return n
            print(f"❌ Valeur minimale : {min_v}")
        except ValueError:
            print("❌ Entrez un nombre valide.")


# ── collecte ─────────────────────────────────────────────────────────────

def collecter_donnees() -> dict:
    """Mode interactif : pose les questions et retourne un dict structuré."""
    print("\n" + "=" * 55)
    print("  🌍  RépartiVert — Calculateur carbone personnel")
    print("=" * 55)
    print("  Basé sur les données ADEME (Base Empreinte®)\n")

    # ── Transport ──
    print("─── 🚗  Transport ───")
    transport_type = _input_choice(
        "Type de transport principal",
        ["voiture", "train", "velo", "avion", "bus", "metro_tram"],
        "voiture",
    )
    km_semaine = _input_float("  Km parcourus par semaine ? ", 0)

    sous_type = None
    if transport_type == "voiture":
        sous_type = _input_choice(
            "  Motorisation", ["thermique", "electrique", "hybride"], "thermique"
        )
    elif transport_type == "train":
        sous_type = _input_choice(
            "  Type de train", ["tgv", "ter"], "tgv"
        )
    elif transport_type == "velo":
        sous_type = _input_choice(
            "  Type de vélo", ["standard", "electrique"], "standard"
        )
    elif transport_type == "avion":
        sous_type = _input_choice(
            "  Type de vol", ["court_courrier", "moyen_courrier", "long_courrier"],
            "moyen_courrier",
        )
    elif transport_type == "bus":
        sous_type = _input_choice("  Type de bus", ["urbain", "interurbain"], "urbain")
    elif transport_type == "metro_tram":
        sous_type = "standard"

    # ── Alimentation ──
    print("\n─── 🍽️  Alimentation ───")
    regime = _input_choice(
        "Régime alimentaire",
        ["vegan", "vegetarien", "omnivore_modere", "omnivore", "viande"],
        "omnivore",
    )

    # ── Logement ──
    print("\n─── 🏠  Logement ───")
    logement_type = _input_choice("Type de logement", ["appartement", "maison"], "appartement")
    surface = _input_float("  Surface (m²) ? ", 5, 50)

    # ── Numérique ──
    print("\n─── 💻  Numérique ───")
    numerique = _input_choice(
        "Consommation numérique",
        ["faible", "moyen", "eleve"],
        "moyen",
    )

    return {
        "transport_principal": transport_type,
        "km_semaine": km_semaine,
        "sous_type_transport": sous_type,
        "alimentation": regime,
        "logement_type": logement_type,
        "surface": surface,
        "numerique": numerique,
    }


# ── calculs ──────────────────────────────────────────────────────────────

def calculer_empreinte(donnees: dict) -> dict:
    """Calcule l'empreinte carbone à partir des données utilisateur."""

    # Transport : kg CO2e / an
    transport_factor = FACTEURS["transport"][donnees["transport_principal"]][donnees["sous_type_transport"]]
    transport_kg = transport_factor * donnees["km_semaine"] * 52

    # Alimentation : kg CO2e / an
    alimentation_kg = FACTEURS["alimentation"][donnees["alimentation"]]["co2_par_jour"] * 365

    # Logement : kg CO2e / an
    logement_kg = FACTEURS["logement"][donnees["logement_type"]]["co2_par_m2_an"] * donnees["surface"]

    # Numérique : kg CO2e / an
    numerique_kg = FACTEURS["numerique"][donnees["numerique"]]["co2_par_an"]

    total_kg = transport_kg + alimentation_kg + logement_kg + numerique_kg
    total_tonnes = round(total_kg / 1000, 1)

    return {
        "total_tonnes": total_tonnes,
        "details_kg": {
            "transport": round(transport_kg, 0),
            "alimentation": round(alimentation_kg, 0),
            "logement": round(logement_kg, 0),
            "numerique": round(numerique_kg, 0),
        },
    }


def actions_recommandees(donnees: dict) -> list:
    """Filtre les actions pertinentes pour le profil utilisateur."""
    actions = []
    for action in FACTEURS["actions_reduction"]:
        condition = action.get("condition")
        if condition is None:
            actions.append(action)
        else:
            # Évaluation simplifiée des conditions
            try:
                alim = donnees.get("alimentation", "")
                tp = donnees.get("transport_principal", "")
                num = donnees.get("numerique", "")
                # Évaluer avec des variables locales
                alimentation = alim
                transport_principal = tp
                numerique = num
                if eval(condition):
                    actions.append(action)
            except Exception:
                pass
    return actions


# ── affichage ────────────────────────────────────────────────────────────

def afficher_resultat(donnees: dict, empreinte: dict):
    """Affiche le résultat formaté dans le terminal."""
    total = empreinte["total_tonnes"]
    ref = FACTEURS["references"]
    moyenne = ref["moyenne_francaise_tonnes"]
    objectif = ref["objectif_2030_tonnes"]

    print("\n" + "═" * 45)
    print("  📊  Ton empreinte carbone :  " + colorise(total, moyenne, objectif))
    print("═" * 45)

    d = empreinte["details_kg"]
    print(f"  🚗  Transport      : {d['transport']:>8.0f} kg CO2e/an")
    print(f"  🍽️   Alimentation   : {d['alimentation']:>8.0f} kg CO2e/an")
    print(f"  🏠  Logement       : {d['logement']:>8.0f} kg CO2e/an")
    print(f"  💻  Numérique      : {d['numerique']:>8.0f} kg CO2e/an")
    print("─" * 45)

    print(f"\n📊  Moyenne française : {moyenne} tonnes CO2e/an")
    print(f"🎯  Objectif 2030    : {objectif} tonnes CO2e/an (Accord de Paris)\n")

    if total <= objectif:
        print("🌟  Félicitations ! Tu es déjà dans la cible 2030 !")
    elif total <= moyenne * 0.5:
        print("👍  Bonne performance ! Tu émets bien moins que la moyenne.")
    elif total <= moyenne:
        print("📉  Tu es sous la moyenne française. Continue tes efforts !")
    else:
        ecart = round(total - objectif, 1)
        print(f"⚠️   Tu es {ecart} tonnes au-dessus de l'objectif 2030.")

    # Actions recommandées
    actions = actions_recommandees(donnees)
    if actions:
        print(f"\n─── 💡 Top {min(3, len(actions))} actions pour réduire ───")
        for i, action in enumerate(actions[:3], 1):
            reduction = action["reduction_tonnes"]
            print(f"  {i}. ✅ {action['titre']} (—{reduction}t CO2e/an)")

    print("\n" + "─" * 45)
    print("  Données : ADEME — Base Empreinte®")
    print("  " + ref["source_url"])
    print("─" * 45 + "\n")


def colorise(total: float, moyenne: float, objectif: float) -> str:
    """Coloration ANSI selon le score."""
    rouge = "\033[91m"
    orange = "\033[93m"
    vert = "\033[92m"
    reset = "\033[0m"

    if total <= objectif:
        return f"{vert}{total} tonnes CO2e/an{reset}"
    elif total <= moyenne:
        return f"{orange}{total} tonnes CO2e/an{reset}"
    else:
        return f"{rouge}{total} tonnes CO2e/an{reset}"


# ── sortie JSON ──────────────────────────────────────────────────────────

def sortie_json(donnees: dict, empreinte: dict):
    """Affiche les résultats au format JSON."""
    resultat = {
        "empreinte": {
            "total_tonnes_co2e_an": empreinte["total_tonnes"],
            "details_kg_co2e_an": empreinte["details_kg"],
        },
        "references": FACTEURS["references"],
        "actions_recommandees": [
            {
                "titre": a["titre"],
                "reduction_tonnes": a["reduction_tonnes"],
            }
            for a in actions_recommandees(donnees)[:5]
        ],
    }
    print(json.dumps(resultat, ensure_ascii=False, indent=2))


# ── point d'entrée ───────────────────────────────────────────────────────

def main():
    args = sys.argv[1:]
    json_mode = "--json" in args

    donnees = collecter_donnees()
    empreinte = calculer_empreinte(donnees)

    if json_mode:
        sortie_json(donnees, empreinte)
    else:
        afficher_resultat(donnees, empreinte)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋  Au revoir ! Pense à réduire ton empreinte 🌍\n")
        sys.exit(0)
