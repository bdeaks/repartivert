"""Tests unitaires pour RépartiVert."""

import json
import os
import sys
import tempfile
from pathlib import Path

# Ajouter le parent au path pour l'import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from repartivert import (
    FACTEURS,
    calculer_empreinte,
    actions_recommandees,
)


# ── Fixtures ─────────────────────────────────────────────────────────────

def profil_transport_velo() -> dict:
    """Profil utilisateur : vélo, vegan, petit appart, faible numérique."""
    return {
        "transport_principal": "velo",
        "km_semaine": 50,
        "sous_type_transport": "standard",
        "alimentation": "vegan",
        "logement_type": "appartement",
        "surface": 30,
        "numerique": "faible",
    }


def profil_gros_emetteur() -> dict:
    """Profil : voiture thermique, viande, grande maison, numérique élevé."""
    return {
        "transport_principal": "voiture",
        "km_semaine": 500,
        "sous_type_transport": "thermique",
        "alimentation": "viande",
        "logement_type": "maison",
        "surface": 150,
        "numerique": "eleve",
    }


def profil_avion() -> dict:
    return {
        "transport_principal": "avion",
        "km_semaine": 300,
        "sous_type_transport": "moyen_courrier",
        "alimentation": "omnivore",
        "logement_type": "appartement",
        "surface": 50,
        "numerique": "moyen",
    }


# ── Tests des données ────────────────────────────────────────────────────


class TestFacteursEmission:
    """Vérifie que le fichier de données est bien formé."""

    def test_facteurs_contient_cles_requises(self):
        assert "transport" in FACTEURS
        assert "alimentation" in FACTEURS
        assert "logement" in FACTEURS
        assert "numerique" in FACTEURS
        assert "actions_reduction" in FACTEURS
        assert "references" in FACTEURS

    def test_transport_contient_modes(self):
        transport = FACTEURS["transport"]
        for mode in ("voiture", "train", "velo", "avion", "bus", "metro_tram"):
            assert mode in transport, f"Transport mode '{mode}' manquant"

    def test_alimentation_contient_regimes(self):
        alim = FACTEURS["alimentation"]
        for regime in ("vegan", "vegetarien", "omnivore_modere", "omnivore", "viande"):
            assert regime in alim, f"Régime '{regime}' manquant"

    def test_logement_a_appartement_et_maison(self):
        assert "appartement" in FACTEURS["logement"]
        assert "maison" in FACTEURS["logement"]

    def test_numerique_a_trois_niveaux(self):
        num = FACTEURS["numerique"]
        for niveau in ("faible", "moyen", "eleve"):
            assert niveau in num, f"Niveau numérique '{niveau}' manquant"

    def test_references_contient_valeurs(self):
        ref = FACTEURS["references"]
        assert ref["moyenne_francaise_tonnes"] == 8.9
        assert ref["objectif_2030_tonnes"] == 2.0

    def test_actions_reduction_non_vide(self):
        assert len(FACTEURS["actions_reduction"]) >= 5


# ── Tests des calculs ────────────────────────────────────────────────────


class TestCalculEmpreinte:
    def test_velo_vegan_petit_appart_donne_emission_faible(self):
        donnees = profil_transport_velo()
        resultat = calculer_empreinte(donnees)
        # Un profil minimaliste doit être < 2 tonnes
        assert resultat["total_tonnes"] < 2.0
        # Le transport à vélo doit être quasi nul
        assert resultat["details_kg"]["transport"] < 10

    def test_gros_emetteur_depasse_moyenne(self):
        donnees = profil_gros_emetteur()
        resultat = calculer_empreinte(donnees)
        # Ce profil doit largement dépasser la moyenne
        assert resultat["total_tonnes"] > 8.9

    def test_details_somme_coherente(self):
        donnees = profil_avion()
        resultat = calculer_empreinte(donnees)
        total_from_details = (
            resultat["details_kg"]["transport"]
            + resultat["details_kg"]["alimentation"]
            + resultat["details_kg"]["logement"]
            + resultat["details_kg"]["numerique"]
        )
        assert abs(total_from_details / 1000 - resultat["total_tonnes"]) < 0.1

    def test_transport_velo_zero_emission(self):
        donnees = {
            "transport_principal": "velo",
            "km_semaine": 0,
            "sous_type_transport": "standard",
            "alimentation": "vegan",
            "logement_type": "appartement",
            "surface": 20,
            "numerique": "faible",
        }
        resultat = calculer_empreinte(donnees)
        assert resultat["details_kg"]["transport"] == 0

    def test_transport_avion_court_courrier(self):
        donnees = {
            "transport_principal": "avion",
            "km_semaine": 100,
            "sous_type_transport": "court_courrier",
            "alimentation": "vegetarien",
            "logement_type": "appartement",
            "surface": 40,
            "numerique": "moyen",
        }
        resultat = calculer_empreinte(donnees)
        assert resultat["details_kg"]["transport"] > 0
        assert resultat["total_tonnes"] > 0

    def test_appartement_vs_maison(self):
        base = {
            "transport_principal": "velo",
            "km_semaine": 0,
            "sous_type_transport": "standard",
            "alimentation": "vegan",
            "numerique": "faible",
            "surface": 70,
        }
        profil_appart = {**base, "logement_type": "appartement"}
        profil_maison = {**base, "logement_type": "maison"}
        r1 = calculer_empreinte(profil_appart)
        r2 = calculer_empreinte(profil_maison)
        # Maison doit émettre plus qu'appartement (35 vs 25 kg/m²)
        assert r2["details_kg"]["logement"] > r1["details_kg"]["logement"]

    def test_numerique_eleve_plus_que_faible(self):
        base = {
            "transport_principal": "velo",
            "km_semaine": 0,
            "sous_type_transport": "standard",
            "alimentation": "vegan",
            "logement_type": "appartement",
            "surface": 30,
        }
        faible = calculer_empreinte({**base, "numerique": "faible"})
        eleve = calculer_empreinte({**base, "numerique": "eleve"})
        assert eleve["details_kg"]["numerique"] > faible["details_kg"]["numerique"]


# ── Tests des actions recommandées ───────────────────────────────────────


class TestActionsRecommandees:
    def test_velo_profil_pas_action_voiture(self):
        donnees = profil_transport_velo()
        actions = actions_recommandees(donnees)
        titres = [a["titre"] for a in actions]
        # Les actions conditionnées par 'voiture' ne doivent pas apparaître
        assert "Passer au train pour les trajets <500 km" not in titres
        assert "Pratiquer le covoiturage quotidien" not in titres

    def test_viande_profil_a_action_alimentation(self):
        donnees = profil_gros_emetteur()
        actions = actions_recommandees(donnees)
        titres = [a["titre"] for a in actions]
        assert "Réduire la viande à 1x/semaine" in titres

    def test_avion_profil_a_action_train(self):
        donnees = profil_avion()
        actions = actions_recommandees(donnees)
        titres = [a["titre"] for a in actions]
        assert "Prendre le train plutôt que l'avion en Europe" in titres

    def test_retourne_au_moins_une_action(self):
        donnees = profil_transport_velo()
        actions = actions_recommandees(donnees)
        assert len(actions) >= 1


# ── Tests des valeurs non-régressives ────────────────────────────────────


class TestNonRegression:
    def test_empreinte_toujours_positive(self):
        """Quel que soit le profil, l'empreinte doit être >= 0."""
        for f in [
            profil_transport_velo,
            profil_gros_emetteur,
            profil_avion,
        ]:
            r = calculer_empreinte(f())
            assert r["total_tonnes"] >= 0
            for v in r["details_kg"].values():
                assert v >= 0

    def test_donnees_json_valides(self):
        """Le fichier JSON doit être valide."""
        path = Path(__file__).resolve().parent.parent / "data" / "facteurs_emission.json"
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        assert data is not None
