import os
import requests
import random
import logging
import hashlib
import time
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# --- Configuração básica ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
load_dotenv()

# --- Chaves / constantes ---
NASA_API_KEY = os.environ.get("NASA_API_KEY")
API_KEY = os.environ.get("GEMINI_API_KEY")
RAWG_API_KEY = os.environ.get("RAWG_API_KEY")
MARVEL_PUBLIC_KEY = os.environ.get("MARVEL_PUBLIC_KEY")
MARVEL_PRIVATE_KEY = os.environ.get("MARVEL_PRIVATE_KEY")

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent"
DEFAULT_TIMEOUT = 6  # segundos para requests externas

# --- Helpers ---
def safe_get(url, params=None, headers=None, timeout=DEFAULT_TIMEOUT):
    try:
        r = requests.get(url, params=params, headers=headers, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        logging.warning(f"safe_get failed: {url} -> {e}")
        return None

def pick_random_from_list(lst):
    if not lst:
        return None
    return random.choice(lst)

def sum_stats_dict(stats_dict):
    try:
        return sum([v for v in stats_dict.values() if isinstance(v, (int, float))])
    except Exception:
        return None

# --- Funções enriquecidas por universo ---


def get_random_pokemon_details():
    """
    Puxa dados ricos do Pokémon: types, abilities, stats, move aleatório, flavor text, imagem.
    Calcula battle_power como soma dos stats (HP, attack, defense, special-attack, special-defense, speed).
    """
    try:
        # pegar total de pokemon (mais robusto)
        root = safe_get("https://pokeapi.co/api/v2/pokemon?limit=1")
        if not root:
            # fallback para id aleatório pequeno
            random_id = random.randint(1, 898)
        else:
            # PokeAPI costuma retornar count em root['count'] quando limit=1
            total = root.get("count") or 898
            random_id = random.randint(1, total)

        p = safe_get(f"https://pokeapi.co/api/v2/pokemon/{random_id}")
        if not p:
            return {"error": "Não foi possível obter Pokémon."}

        species = safe_get(p.get("species", {}).get("url")) or {}
        # types, abilities, stats, moves
        types = [t["type"]["name"] for t in p.get("types", [])]
        abilities = [a["ability"]["name"] for a in p.get("abilities", [])]
        stats = {s["stat"]["name"]: s["base_stat"] for s in p.get("stats", [])}
        moves = [m["move"]["name"] for m in p.get("moves", [])]
        move = pick_random_from_list(moves)

        # flavor text (species)
        flavor_entries = species.get("flavor_text_entries", []) if species else []
        flavor = None
        for entry in flavor_entries:
            if entry.get("language", {}).get("name") == "en":
                flavor = entry.get("flavor_text")
                break
        if not flavor and flavor_entries:
            flavor = flavor_entries[0].get("flavor_text")

        artwork = p.get("sprites", {}).get("other", {}).get("official-artwork", {}).get("front_default")

        # Battle power heurístico: soma dos stats
        bp = sum_stats_dict(stats) or random.randint(30, 300)

        return {
            "name": p.get("name", "").capitalize(),
            "description": flavor or f"Tipos: {', '.join(types)}",
            "image_url": artwork,
            "types": types,
            "abilities": abilities,
            "stats": stats,
            "sample_move": move,
            "battle_power": bp,
            "raw": p
        }
    except Exception as e:
        logging.error(f"Erro em get_random_pokemon_details: {e}")
        return None


def get_random_rick_and_morty_character_real():
    """
    Retorna personagem com info de episódios e location resolvida.
    Battle_power heurístico: número de episódios em que aparece * 10.
    """
    try:
        root = safe_get("https://rickandmortyapi.com/api/character")
        if not root:
            return None
        total_pages = root.get("info", {}).get("pages", 1)
        page = random.randint(1, total_pages)
        page_data = safe_get(f"https://rickandmortyapi.com/api/character?page={page}")
        if not page_data:
            return None
        character = pick_random_from_list(page_data.get("results", []))
        if not character:
            return None

        # episodes count
        episodes = character.get("episode", []) or []
        ep_count = len(episodes)

        # origin / location resolution (first attempt)
        origin_url = character.get("origin", {}).get("url")
        origin_name = character.get("origin", {}).get("name")
        origin_data = safe_get(origin_url) if origin_url else None
        origin_detail = origin_data.get("name") if origin_data else origin_name

        bp = ep_count * 10 + (50 if character.get("status") == "Alive" else 0)

        return {
            "name": character.get("name"),
            "description": f"Espécie: {character.get('species')}, Status: {character.get('status')}, Origem: {origin_detail}",
            "image_url": character.get("image"),
            "species": character.get("species"),
            "status": character.get("status"),
            "origin": origin_detail,
            "episode_count": ep_count,
            "battle_power": bp,
            "raw": character
        }
    except Exception as e:
        logging.error(f"Erro em get_random_rick_and_morty_character_real: {e}")
        return None


def get_random_naruto_character_real():
    """
    Dattebayo API: traz clan, affiliation, skills se disponíveis.
    Battle_power heurístico: número de jutsus * 20 (se houver).
    """
    try:
        data = safe_get("https://dattebayo-api.onrender.com/characters")
        if not data:
            return None
        characters = data.get("characters", []) or []
        if not characters:
            return None
        c = pick_random_from_list(characters)

        # campos variados
        name = c.get("name")
        clan = c.get("clan") or []
        affiliation = c.get("affiliation") or []
        images = c.get("images") or []
        jutsus = c.get("jutsus") or []
        jutsu_count = len(jutsus)

        bp = jutsu_count * 20 + (50 if c.get("rank") else 0)

        return {
            "name": name,
            "description": f"Clã: {', '.join(clan) if clan else 'N/A'} | Afiliação: {', '.join(affiliation) if affiliation else 'N/A'}",
            "image_url": images[0] if images else None,
            "clan": clan,
            "affiliation": affiliation,
            "jutsus": jutsus,
            "battle_power": bp,
            "raw": c
        }
    except Exception as e:
        logging.error(f"Erro em get_random_naruto_character_real: {e}")
        return None


def get_random_dragonball_character_real():
    """
    Dragon Ball API: tenta pegar ki, race, transforms se disponíveis.
    Battle_power: usa ki quando disponível.
    """
    try:
        res = safe_get("https://dragonball-api.com/api/characters")
        if not res:
            return None
        items = res.get("items", []) or []
        if not items:
            return None
        c = pick_random_from_list(items)

        name = c.get("name")
        race = c.get("race")
        ki = c.get("ki") or c.get("powerLevel") or None
        image = c.get("image")

        bp = None
        try:
            if ki:
                bp = float(ki)
            else:
                # fallback para atributos numéricos aleatórios
                bp = random.randint(50, 500)
        except Exception:
            bp = random.randint(50, 500)

        return {
            "name": name,
            "description": f"Raça: {race} | Ki: {ki or 'N/A'}",
            "image_url": image,
            "race": race,
            "ki": ki,
            "battle_power": bp,
            "raw": c
        }
    except Exception as e:
        logging.error(f"Erro em get_random_dragonball_character_real: {e}")
        return None


def get_random_star_wars_people_real():
    """
    SWAPI: pega pessoa aleatória e resolve homeworld para algo legível.
    Battle_power heurístico: baseia-se em mass (quando numérico).
    """
    try:
        root = safe_get("https://swapi.dev/api/people/")
        if not root:
            return None
        count = root.get("count", 0) or 1
        random_id = random.randint(1, max(1, count))
        person = safe_get(f"https://swapi.dev/api/people/{random_id}/")
        if not person:
            return None

        homeworld_url = person.get("homeworld")
        homeworld_name = None
        if homeworld_url:
            hw = safe_get(homeworld_url)
            homeworld_name = hw.get("name") if hw else homeworld_url
        bp = None
        mass = person.get("mass")
        try:
            bp = float(mass.replace(",", "")) if isinstance(mass, str) and mass.replace(",", "").replace(".", "").isdigit() else None
        except Exception:
            bp = None
        if not bp:
            bp = random.randint(20, 150)
        return {
            "name": person.get("name"),
            "description": f"Gênero: {person.get('gender')}, Planeta Natal: {homeworld_name or 'N/A'}",
            "image_url": None,
            "homeworld": homeworld_name,
            "mass": mass,
            "battle_power": bp,
            "raw": person
        }
    except Exception as e:
        logging.error(f"Erro em get_random_star_wars_people_real: {e}")
        return None


def get_random_got_character_real():
    """
    An API of Ice and Fire: traz name, gender, aliases, books, died.
    battle_power heurístico: número de livros em que aparece * 10.
    """
    try:
        # escolhe um id razoável
        random_id = random.randint(1, 2138)
        c = safe_get(f"https://anapioficeandfire.com/api/characters/{random_id}")
        if not c:
            return None
        books = c.get("books", []) or []
        bp = len(books) * 10 + (0 if c.get("died") else 20)
        return {
            "name": c.get("name") or (c.get("aliases") and c.get("aliases")[0]) or "Desconhecido",
            "description": f"Gênero: {c.get('gender') or 'N/A'} | Causa da morte: {c.get('died') or 'Vivo'}",
            "image_url": None,
            "aliases": c.get("aliases"),
            "books": books,
            "battle_power": bp,
            "raw": c
        }
    except Exception as e:
        logging.error(f"Erro em get_random_got_character_real: {e}")
        return None


def get_nasa_apod(key):
    """
    APOD enchanced: traz hdurl, copyright, date, explanation.
    battle_power: não aplicável (colocamos uma base).
    """
    try:
        if not key:
            return {"error": "NASA_API_KEY não configurada."}
        p = safe_get(f"https://api.nasa.gov/planetary/apod?api_key={key}")
        if not p:
            return None
        bp = 30  # arbitrário — conteúdo científico não tem 'poder'
        return {
            "name": p.get("title"),
            "description": p.get("explanation"),
            "image_url": p.get("url"),
            "hdurl": p.get("hdurl"),
            "date": p.get("date"),
            "copyright": p.get("copyright"),
            "battle_power": bp,
            "raw": p
        }
    except Exception as e:
        logging.error(f"Erro em get_nasa_apod: {e}")
        return None


def get_random_ghibli_film_real():
    """
    Ghibli: traz director, producer, rt_score.
    battle_power: usa rt_score quando numérico.
    """
    try:
        films = safe_get("https://ghibliapi.vercel.app/films")
        if not films:
            return None
        film = pick_random_from_list(films)
        rt = None
        try:
            rt = int(film.get("rt_score")) if film.get("rt_score") else None
        except Exception:
            rt = None
        bp = rt or random.randint(10, 90)
        return {
            "name": film.get("title"),
            "description": film.get("description"),
            "image_url": film.get("image"),
            "director": film.get("director"),
            "producer": film.get("producer"),
            "rt_score": film.get("rt_score"),
            "battle_power": bp,
            "raw": film
        }
    except Exception as e:
        logging.error(f"Erro em get_random_ghibli_film_real: {e}")
        return None


def get_random_amiibo_real():
    try:
        data = safe_get("https://www.amiiboapi.com/api/amiibo/")
        if not data:
            return None
        amiibos = data.get("amiibo", []) or []
        a = pick_random_from_list(amiibos)
        bp = 40
        return {
            "name": a.get("name"),
            "description": f"Série: {a.get('gameSeries')}, Type: {a.get('type')}",
            "image_url": a.get("image"),
            "gameSeries": a.get("gameSeries"),
            "type": a.get("type"),
            "release": a.get("release"),
            "battle_power": bp,
            "raw": a
        }
    except Exception as e:
        logging.error(f"Erro em get_random_amiibo_real: {e}")
        return None


def get_random_rawg_game():
    """
    RAWG: traz gêneros, plataformas, metacritic, tags.
    battle_power heurístico: metacritic ou rating * 20.
    """
    if not RAWG_API_KEY:
        return {"error": "RAWG_API_KEY não está configurada."}
    try:
        # pegar total de jogos
        resp = safe_get(f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&page_size=1")
        if not resp:
            return None
        total = resp.get("count", 0) or 0
        # escolhe página e index
        random_offset = random.randint(0, max(0, total - 1))
        page = random_offset // 20 + 1
        resp_page = safe_get(f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&page_size=20&page={page}")
        if not resp_page:
            return None
        results = resp_page.get("results", []) or []
        game = pick_random_from_list(results)
        if not game:
            return None
        genres = [g["name"] for g in game.get("genres", [])]
        platforms = [p["platform"]["name"] for p in game.get("platforms", [])]
        metacritic = game.get("metacritic")
        rating = game.get("rating")
        bp = None
        if metacritic:
            try:
                bp = int(metacritic)
            except:
                bp = None
        if not bp and rating:
            try:
                bp = float(rating) * 20
            except:
                bp = random.randint(20, 90)
        return {
            "name": game.get("name"),
            "description": game.get("released") and f"Lançamento: {game.get('released')}" or game.get("slug"),
            "image_url": game.get("background_image"),
            "genres": genres,
            "platforms": platforms,
            "metacritic": metacritic,
            "rating": rating,
            "battle_power": bp,
            "raw": game
        }
    except Exception as e:
        logging.error(f"Erro em get_random_rawg_game: {e}")
        return None


def get_random_marvel_character():
    """
    Marvel: traz counts de comics/series/events e thumbnail completo.
    battle_power: baseado em comics.available quando possível.
    """
    if not MARVEL_PUBLIC_KEY or not MARVEL_PRIVATE_KEY:
        return {"error": "Chaves da API da Marvel não configuradas."}
    try:
        ts = str(int(time.time()))
        combined = ts + MARVEL_PRIVATE_KEY + MARVEL_PUBLIC_KEY
        hash_string = hashlib.md5(combined.encode("utf-8")).hexdigest()

        # pegar total
        total_resp = safe_get(f"https://gateway.marvel.com:443/v1/public/characters?ts={ts}&apikey={MARVEL_PUBLIC_KEY}&hash={hash_string}&limit=1")
        if not total_resp:
            return None
        total = total_resp.get("data", {}).get("total", 0) or 0
        offset = random.randint(0, max(0, total - 1))
        resp = safe_get(f"https://gateway.marvel.com:443/v1/public/characters?ts={ts}&apikey={MARVEL_PUBLIC_KEY}&hash={hash_string}&offset={offset}&limit=1")
        if not resp:
            return None
        char = resp.get("data", {}).get("results", [None])[0]
        if not char:
            return None
        description = char.get("description") or "Sem descrição disponível."
        thumbnail = char.get("thumbnail", {})
        image_url = None
        if thumbnail:
            path = thumbnail.get("path")
            ext = thumbnail.get("extension")
            image_url = f"{path}/standard_fantastic.{ext}" if path and ext else None
        comics_count = char.get("comics", {}).get("available", 0)
        series_count = char.get("series", {}).get("available", 0)
        events_count = char.get("events", {}).get("available", 0)
        bp = comics_count or (series_count * 5) or 10

        return {
            "name": char.get("name"),
            "description": description,
            "image_url": image_url,
            "comics_available": comics_count,
            "series_available": series_count,
            "events_available": events_count,
            "battle_power": bp,
            "raw": char
        }
    except Exception as e:
        logging.error(f"Erro em get_random_marvel_character: {e}")
        return None


def get_random_valorant_agent():
    """
    Valorant API: traz habilidades detalhadas (abilities).
    battle_power heurístico: número de abilities * 25
    """
    try:
        root = safe_get("https://valorant-api.com/v1/agents?isPlayableCharacter=true")
        if not root:
            return None
        agents = root.get("data", []) or []
        agent = pick_random_from_list(agents)
        if not agent:
            return None
        uuid = agent.get("uuid")
        details = safe_get(f"https://valorant-api.com/v1/agents/{uuid}?language=pt-BR") or {}
        data = details.get("data") or agent
        abilities = data.get("abilities", []) or []
        # convert abilities to simple list
        ab_list = [{"name": a.get("displayName"), "description": a.get("description"), "cost": a.get("cost")} for a in abilities]
        bp = max(30, len(ab_list) * 25)
        return {
            "name": data.get("displayName"),
            "description": data.get("description") or "",
            "image_url": data.get("fullPortrait"),
            "abilities": ab_list,
            "role": data.get("role", {}).get("displayName") if data.get("role") else None,
            "battle_power": bp,
            "raw": data
        }
    except Exception as e:
        logging.error(f"Erro em get_random_valorant_agent: {e}")
        return None


def get_dnd_races_real():
    """
    D&D: traz detalhes da raça selecionada (traits, speed).
    battle_power heurístico: speed + número de traits.
    """
    try:
        root = safe_get("https://www.dnd5eapi.co/api/races")
        if not root:
            return None
        results = root.get("results", []) or []
        r = pick_random_from_list(results)
        if not r:
            return None
        detail = safe_get(f"https://www.dnd5eapi.co{r.get('url')}")
        if not detail:
            return {"name": r.get("name"), "description": "Raça (detalhes indisponíveis).", "image_url": None}
        traits = detail.get("traits", []) or []
        speed = detail.get("speed") or 30
        bp = (speed or 30) + len(traits) * 5
        return {
            "name": detail.get("name"),
            "description": detail.get("alignment") or detail.get("language_desc") or "Raça de D&D",
            "traits": [t.get("name") for t in traits],
            "speed": speed,
            "battle_power": bp,
            "raw": detail
        }
    except Exception as e:
        logging.error(f"Erro em get_dnd_races_real: {e}")
        return None


def get_dnd_classes_real():
    """
    D&D Classe: traz hit_die, proficiencies.
    battle_power heurístico: hit_die * 10 + proficiencies count * 2
    """
    try:
        root = safe_get("https://www.dnd5eapi.co/api/classes")
        if not root:
            return None
        results = root.get("results", []) or []
        c = pick_random_from_list(results)
        if not c:
            return None
        detail = safe_get(f"https://www.dnd5eapi.co{c.get('url')}")
        if not detail:
            return {"name": c.get("name"), "description": "Classe (detalhes indisponíveis)."}
        hit_die = detail.get("hit_die") or 6
        profs = detail.get("proficiencies", []) or []
        bp = hit_die * 10 + len(profs) * 2
        return {
            "name": detail.get("name"),
            "description": detail.get("name") + " - " + (detail.get("desc", [None])[0] or ""),
            "hit_die": hit_die,
            "proficiencies": [p.get("name") for p in profs],
            "battle_power": bp,
            "raw": detail
        }
    except Exception as e:
        logging.error(f"Erro em get_dnd_classes_real: {e}")
        return None


def get_dnd_spells_real():
    """
    D&D Spells: traz nível, components, school.
    battle_power heurístico: nível * 10 + (10 se damage school)
    """
    try:
        root = safe_get("https://www.dnd5eapi.co/api/spells")
        if not root:
            return None
        results = root.get("results", []) or []
        s = pick_random_from_list(results)
        if not s:
            return None
        detail = safe_get(f"https://www.dnd5eapi.co{s.get('url')}")
        if not detail:
            return {"name": s.get("name"), "description": "Feitiço (detalhes indisponíveis)."}
        level = detail.get("level") or 0
        school = detail.get("school", {}).get("name") if isinstance(detail.get("school"), dict) else detail.get("school")
        components = detail.get("components", []) or []
        bp = level * 10 + (15 if school and school.lower() in ["evocation", "necromancy", "conjuration"] else 0)
        return {
            "name": detail.get("name"),
            "description": detail.get("desc", [None])[0] if isinstance(detail.get("desc"), list) else detail.get("desc") or "",
            "level": level,
            "school": school,
            "components": components,
            "battle_power": bp,
            "raw": detail
        }
    except Exception as e:
        logging.error(f"Erro em get_dnd_spells_real: {e}")
        return None

# --- Mapas de APIs / categorias (mantive sua organização) ---
APIS_LIVRE = {
    "Pokemon": get_random_pokemon_details,
    "Rick and Morty": get_random_rick_and_morty_character_real,
    "Star Wars Character": get_random_star_wars_people_real,
    "D&D Race": get_dnd_races_real,
    "D&D Class": get_dnd_classes_real,
    "D&D Spell": get_dnd_spells_real,
    "Dragon Ball": get_random_dragonball_character_real,
    "Studio Ghibli": get_random_ghibli_film_real,
    "Amiibo": get_random_amiibo_real,
    "NASA APOD": lambda: get_nasa_apod(NASA_API_KEY),
    "RAWG Games": get_random_rawg_game,
}

APIS_13_ANOS = {
    **APIS_LIVRE,
    "Game of Thrones": get_random_got_character_real,
    "Valorant Agent": get_random_valorant_agent,
}

APIS_18_ANOS = {
    **APIS_13_ANOS,
    "Marvel Character": get_random_marvel_character,
}

DYNAMIC_API_MAP = {
    "pokemon": get_random_pokemon_details,
    "rickandmorty": get_random_rick_and_morty_character_real,
    "starwars-character": get_random_star_wars_people_real,
    "dnd-race": get_dnd_races_real,
    "dnd-class": get_dnd_classes_real,
    "dnd-spell": get_dnd_spells_real,
    "dragonball": get_random_dragonball_character_real,
    "valorant": get_random_valorant_agent,
    "naruto": get_random_naruto_character_real,
    "ghibli": get_random_ghibli_film_real,
    "amiibo": get_random_amiibo_real,
    "nasa-apod": lambda: get_nasa_apod(NASA_API_KEY),
    "got": get_random_got_character_real,
    "rawg": get_random_rawg_game,
    "marvel": get_random_marvel_character,
}

# --- Flask app e rotas (mantive suas rotas originais) ---
app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return render_template('index.html')

@app.route("/api/<api_name>/random", methods=["GET"])
def get_random_item_from_api(api_name):
    api_func = DYNAMIC_API_MAP.get(api_name)
    if not api_func:
        return jsonify({"error": f"API '{api_name}' não encontrada."}), 404
    try:
        item = api_func()
        if item is None:
            return jsonify({"error": f"Não foi possível obter um item da API {api_name}."}), 500
        # Se for dicionário com 'error' retornado (por falta de chave), devolve direto
        if isinstance(item, dict) and item.get("error"):
            return jsonify(item), 200
        return jsonify(item), 200
    except Exception as e:
        logging.error(f"Erro ao chamar a API '{api_name}': {e}")
        return jsonify({"error": f"Ocorreu um erro ao obter o item da API {api_name}. Por favor, tente novamente."}), 500

@app.route("/api/crossover/by-universe/<universe_name>", methods=["GET"])
def get_crossover_by_universe(universe_name):
    apis_map = {**APIS_LIVRE, **APIS_13_ANOS, **APIS_18_ANOS}
    universe_name = requests.utils.unquote(universe_name)
    if universe_name not in apis_map:
        return jsonify({"error": f"Universo '{universe_name}' não encontrado."}), 404
    api1_func = apis_map[universe_name]
    api_list = list(apis_map.keys())
    api2_name = random.choice(api_list)
    while api2_name == universe_name:
        api2_name = random.choice(api_list)
    api2_func = apis_map[api2_name]
    try:
        item1 = api1_func()
        item2 = api2_func()
        if item1 and item2:
            return jsonify({
                "crossover_data": {
                    "universe1": universe_name,
                    "universe2": api2_name,
                    "item1": item1,
                    "item2": item2
                }
            }), 200
    except Exception as e:
        logging.error(f"Erro ao gerar crossover entre '{universe_name}' e '{api2_name}': {e}")
        return jsonify({"error": "Não foi possível gerar um crossover. Algumas APIs podem estar offline."}), 500
    return jsonify({"error": "Não foi possível gerar um crossover. Os itens não foram encontrados."}), 500

@app.route("/api/crossover/random", methods=["GET"])
def get_random_crossover_default():
    return get_random_crossover_by_age(18)

@app.route("/api/crossover/random/<int:age>", methods=["GET"])
def get_random_crossover_by_age(age):
    if age < 13:
        api_list = APIS_LIVRE
    elif 13 <= age < 18:
        api_list = APIS_13_ANOS
    else:
        api_list = APIS_18_ANOS
    api_names = list(api_list.keys())
    if len(api_names) < 2:
        return jsonify({"error": "Não há APIs suficientes para um crossover nesta faixa etária."}), 500
    MAX_ATTEMPTS = 6
    for attempt in range(MAX_ATTEMPTS):
        try:
            a1 = random.choice(api_names)
            a2 = random.choice(api_names)
            while a1 == a2:
                a2 = random.choice(api_names)
            item1 = api_list[a1]()
            item2 = api_list[a2]()
            if item1 and item2:
                return jsonify({"crossover_data": {"universe1": a1, "universe2": a2, "item1": item1, "item2": item2}}), 200
        except Exception as e:
            logging.warning(f"Tentativa {attempt+1} falhou: {e}")
            continue
    return jsonify({"error": "Não foi possível obter um crossover após várias tentativas. Algumas APIs podem estar offline."}), 500

@app.route('/api/vision', methods=['POST'])
def handle_vision_request():
    logging.info("Received a POST request at /api/vision")
    try:
        data = request.get_json()
        if not data:
            logging.error("Request body is empty or not a valid JSON.")
            return jsonify({"error": "Request body cannot be empty"}), 400
    except Exception as e:
        logging.error(f"Failed to parse JSON: {e}")
        return jsonify({"error": "Invalid JSON format"}), 400

    base64_image_data = data.get('base64ImageData')
    prompt_text = data.get('prompt')

    if not base64_image_data:
        logging.error("Missing 'base64ImageData' field.")
        return jsonify({"error": "Missing 'base64ImageData' in the request body"}), 400
    if not prompt_text:
        logging.error("Missing 'prompt' field.")
        return jsonify({"error": "Missing 'prompt' in the request body"}), 400

    try:
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": prompt_text},
                        {
                            "inlineData": {
                                "mimeType": "image/png",
                                "data": base64_image_data
                            }
                        }
                    ]
                }
            ],
            "systemInstruction": {
                "parts": [{"text": "You are a helpful assistant that describes images."}]
            }
        }

        headers = {'Content-Type': 'application/json'}
        response = requests.post(f"{GEMINI_API_URL}?key={API_KEY}", json=payload, headers=headers, timeout=10)
        response.raise_for_status()
        result = response.json()
        text = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'Não foi possível gerar uma descrição.')
        return jsonify({"description": text}), 200

    except requests.exceptions.RequestException as e:
        logging.error(f"Erro ao chamar a API do Gemini: {e}")
        return jsonify({"error": "Erro ao processar a imagem. Verifique a chave da API e a conexão."}), 500
    except Exception as e:
        logging.error(f"Unexpected error in vision endpoint: {e}")
        return jsonify({"error": "An internal server error occurred"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
