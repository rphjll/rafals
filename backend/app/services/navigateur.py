"""Reconnaître l'appareil et le navigateur d'après la « carte d'identité » qu'envoie tout navigateur (User-Agent).
Sert aux retours « Un problème ? Une idée ? » (RM-RETOURS) et à la liste des appareils connectés (RM-COMPTES, lot 19.7)."""

import re

# Ordre important : Edge et Opera se présentent aussi comme Chrome, et Chrome comme Safari
_NAVIGATEURS = (("Edg/", "Edge"), ("OPR/", "Opera"), ("SamsungBrowser", "Samsung Internet"), ("Firefox/", "Firefox"),
                ("FxiOS", "Firefox"), ("CriOS", "Chrome"), ("Chrome/", "Chrome"), ("Safari/", "Safari"))
_SYSTEMES = (("Android", "Android"), ("iPhone", "iPhone"), ("iPad", "iPad"), ("Windows", "Windows"),
             ("Mac OS X", "Mac"), ("CrOS", "Chromebook"), ("Linux", "Linux"))


def appareil_et_navigateur(user_agent: str | None) -> tuple[str, str]:
    """Ex. « Mozilla/5.0 (Linux; Android 14…) … Chrome/130… Mobile Safari/537.36 » → (« telephone », « Chrome sur Android »)."""
    ua = user_agent or ""
    navigateur = next((nom for marque, nom in _NAVIGATEURS if marque in ua), "Navigateur inconnu")
    systeme = next((nom for marque, nom in _SYSTEMES if marque in ua), None)
    telephone = bool(re.search(r"Mobi|Android|iPhone|iPad", ua))
    return ("telephone" if telephone else "ordinateur"), (f"{navigateur} sur {systeme}" if systeme else navigateur)


def type_appareil(user_agent: str | None) -> str:
    """Pour l'icône des appareils connectés (demande de Raphael du 08/12/2026) : « telephone », « tablette » ou « ordinateur ».
    Une tablette Android n'écrit pas « Mobile » ; un iPad écrit « iPad ». Ex. Galaxy Tab → tablette ; Pixel 8 → telephone.
    (Les retours gardent seulement téléphone / ordinateur : leur table n'accepte que ces deux mots.)"""
    ua = user_agent or ""
    if re.search(r"iPad|Tablet", ua) or ("Android" in ua and "Mobile" not in ua):
        return "tablette"
    return "telephone" if re.search(r"Mobi|iPhone|Android", ua) else "ordinateur"
