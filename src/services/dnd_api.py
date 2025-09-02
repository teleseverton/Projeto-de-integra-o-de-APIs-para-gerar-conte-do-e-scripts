import requests
import random

def get_dnd_races():
    """Obtém lista de raças de D&D"""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/races")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_dnd_classes():
    """Obtém lista de classes de D&D"""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/classes")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def get_dnd_spells():
    """Obtém lista de feitiços de D&D"""
    try:
        response = requests.get("https://www.dnd5eapi.co/api/spells")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def search_dnd_race(race_name):
    """Busca uma raça de D&D e retorna seus detalhes."""
    try:
        response = requests.get(f"https://www.dnd5eapi.co/api/races/{race_name.lower()}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def search_dnd_class(class_name):
    """Busca uma classe de D&D e retorna seus detalhes."""
    try:
        response = requests.get(f"https://www.dnd5eapi.co/api/classes/{class_name.lower()}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

def search_dnd_spell(spell_name):
    """Busca um feitiço de D&D e retorna seus detalhes."""
    try:
        response = requests.get(f"https://www.dnd5eapi.co/api/spells/{spell_name.lower()}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None