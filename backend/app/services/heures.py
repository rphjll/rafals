"""Une heure écrite partout pareil, comme sur les écrans (frontend/src/outils/dates.ts, texteHeure) : « 9 h », « 9 h 05 »."""


def texte_heure(heures: int, minutes: int) -> str:
    """Ex. (9, 0) → « 9 h » ; (9, 5) → « 9 h 05 »."""
    return f"{heures} h {minutes:02d}" if minutes else f"{heures} h"
