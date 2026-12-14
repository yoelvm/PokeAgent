"""Shared constants used across PokeAgent."""


TYPE_ALIASES = {
    "normal": "normal",
    "fuego": "fire",
    "fire": "fire",
    "agua": "water",
    "water": "water",
    "electrico": "electric",
    "electrica": "electric",
    "electric": "electric",
    "planta": "grass",
    "grass": "grass",
    "hielo": "ice",
    "ice": "ice",
    "lucha": "fighting",
    "fighting": "fighting",
    "veneno": "poison",
    "poison": "poison",
    "tierra": "ground",
    "ground": "ground",
    "volador": "flying",
    "flying": "flying",
    "psiquico": "psychic",
    "psychic": "psychic",
    "bicho": "bug",
    "bug": "bug",
    "roca": "rock",
    "rock": "rock",
    "fantasma": "ghost",
    "ghost": "ghost",
    "dragon": "dragon",
    "siniestro": "dark",
    "dark": "dark",
    "acero": "steel",
    "steel": "steel",
    "hada": "fairy",
    "fairy": "fairy",
}


VERSION_GROUP_OPTIONS = {
    "Red / Blue": "red-blue",
    "Yellow": "yellow",
    "Gold / Silver": "gold-silver",
    "Crystal": "crystal",
    "Ruby / Sapphire": "ruby-sapphire",
    "Emerald": "emerald",
    "FireRed / LeafGreen": "firered-leafgreen",
    "Diamond / Pearl": "diamond-pearl",
    "Platinum": "platinum",
    "HeartGold / SoulSilver": "heartgold-soulsilver",
    "Black / White": "black-white",
    "Black 2 / White 2": "black-2-white-2",
    "X / Y": "x-y",
    "Omega Ruby / Alpha Sapphire": (
        "omega-ruby-alpha-sapphire"
    ),
    "Sun / Moon": "sun-moon",
    "Ultra Sun / Ultra Moon": "ultra-sun-ultra-moon",
    "Let's Go Pikachu / Eevee": (
        "lets-go-pikachu-lets-go-eevee"
    ),
    "Sword / Shield": "sword-shield",
    "Brilliant Diamond / Shining Pearl": (
        "brilliant-diamond-shining-pearl"
    ),
    "Legends: Arceus": "legends-arceus",
    "Scarlet / Violet": "scarlet-violet",
}


def _normalize_game_alias(value: str) -> str:
    """Normalize a game name for natural-language matching."""
    return " ".join(
        value.lower()
        .replace("/", " ")
        .replace(":", "")
        .replace("'", "")
        .split()
    )


GAME_ALIASES = {}

for game_label, version_group in VERSION_GROUP_OPTIONS.items():
    GAME_ALIASES[
        _normalize_game_alias(game_label)
    ] = version_group

    GAME_ALIASES[
        version_group
    ] = version_group