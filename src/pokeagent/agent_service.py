from __future__ import annotations

import re
import unicodedata
from pokeagent.ability_service import AbilityService
from pokeagent.item_service import ItemService
from pokeagent.move_service import MoveService

from pokeagent.models import (
    AgentIntent,
    Pokemon,
    Team,
    TeamLegalityResult,
)
from pokeagent.service import PokedexService
from pokeagent.team_service import TeamService
from pokeagent.legality_service import LegalityService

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
GAME_ALIASES = {
    "red blue": "red-blue",
    "red-blue": "red-blue",
    "yellow": "yellow",
    "gold silver": "gold-silver",
    "gold-silver": "gold-silver",
    "crystal": "crystal",
    "ruby sapphire": "ruby-sapphire",
    "ruby-sapphire": "ruby-sapphire",
    "emerald": "emerald",
    "firered leafgreen": "firered-leafgreen",
    "firered-leafgreen": "firered-leafgreen",
    "diamond pearl": "diamond-pearl",
    "diamond-pearl": "diamond-pearl",
    "platinum": "platinum",
    "heartgold soulsilver": "heartgold-soulsilver",
    "heartgold-soulsilver": "heartgold-soulsilver",
    "black white": "black-white",
    "black-white": "black-white",
    "black 2 white 2": "black-2-white-2",
    "black-2-white-2": "black-2-white-2",
    "x y": "x-y",
    "x-y": "x-y",
    "omega ruby alpha sapphire": (
        "omega-ruby-alpha-sapphire"
    ),
    "sun moon": "sun-moon",
    "sun-moon": "sun-moon",
    "ultra sun ultra moon": (
        "ultra-sun-ultra-moon"
    ),
    "sword shield": "sword-shield",
    "sword-shield": "sword-shield",
    "scarlet violet": "scarlet-violet",
    "scarlet-violet": "scarlet-violet",
}


class AgentService:
    """Interpret natural-language requests for PokeAgent."""

    def __init__(self) -> None:
        self.pokedex = PokedexService()
        self.moves = MoveService()
        self.abilities = AbilityService()
        self.items = ItemService()
        self.teams = TeamService()
        self.legality = LegalityService()

    def _normalize_text(
        self,
        text: str,
     ) -> str:
        """Normalize text for intent detection."""
        normalized = (
            unicodedata.normalize(
                "NFKD",
                text,
            )
            .encode(
                "ascii",
                "ignore",
            )
            .decode("ascii")
            .lower()
            .strip()
        )

        normalized = re.sub(
            r"[¿?!.]+$",
            "",
            normalized,
        )

        normalized = re.sub(
            r"\s+",
            " ",
            normalized,
        )

        return normalized

    def parse_intent(
        self,
        text: str,
     ) -> AgentIntent:
        """Convert natural language into a structured intent."""
        original_text = text.strip()

        if not original_text:
         return AgentIntent(
            intent="unknown",
            original_text=text,
        )

        normalized = self._normalize_text(
           original_text
        )

        help_patterns = {
         "ayuda",
         "help",
         "que puedes hacer",
         "que sabes hacer",
         "como funciona",
        }

        if normalized in help_patterns:
          return AgentIntent(
            intent="help",
            original_text=original_text,
        )

        move_patterns = [
            r"^(?:busca|buscame|encuentra|muestra|muestrame)\s+"
            r"(?:el\s+)?movimiento\s+(.+)$",
            r"^(?:find|show|search)\s+move\s+(.+)$",
        ]

        for pattern in move_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="find_move",
                    entities={
                        "move": match.group(1).strip(),
                    },
                    original_text=original_text,
                )

        ability_patterns = [
            r"^(?:busca|buscame|encuentra|muestra|muestrame)\s+"
            r"(?:la\s+)?habilidad\s+(.+)$",
            r"^(?:find|show|search)\s+ability\s+(.+)$",
        ]

        for pattern in ability_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="find_ability",
                    entities={
                        "ability": match.group(1).strip(),
                    },
                    original_text=original_text,
                )

        item_patterns = [
            r"^(?:busca|buscame|encuentra|muestra|muestrame)\s+"
            r"(?:el\s+)?objeto\s+(.+)$",
            r"^que\s+hace\s+(.+)$",
            r"^(?:find|show|search)\s+item\s+(.+)$",
        ]

        for pattern in item_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="find_item",
                    entities={
                        "item": match.group(1).strip(),
                    },
                    original_text=original_text,
                )
        type_patterns = [
            (
                r"^(?:que|cuales)\s+pokemon\s+son\s+"
                r"(.+?)\s+y\s+(.+)$"
            ),
            (
                r"^(?:busca|muestra|muestrame|ensename)\s+"
                r"pokemon\s+de\s+tipo\s+(.+)$"
            ),
            (
                r"^pokemon\s+de\s+tipo\s+(.+)$"
            ),
        ]

        for pattern in type_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                groups = match.groups()

                if len(groups) == 2:
                    return AgentIntent(
                        intent="find_by_types",
                        entities={
                            "primary_type": (
                                groups[0].strip()
                            ),
                            "secondary_type": (
                                groups[1].strip()
                            ),
                        },
                        original_text=original_text,
                    )

                return AgentIntent(
                    intent="find_by_types",
                    entities={
                        "primary_type": (
                            groups[0].strip()
                        ),
                    },
                    original_text=original_text,
                )
        generation_patterns = [
            (
                r"^(?:muestra|muestrame|ensename|busca)\s+"
                r"(?:los\s+)?pokemon\s+de\s+"
                r"(?:la\s+)?generacion\s+(\d+)$"
            ),
            (
                r"^pokemon\s+de\s+"
                r"(?:la\s+)?generacion\s+(\d+)$"
            ),
            (
                r"^(?:muestra|muestrame|ensename)\s+"
                r"(?:la\s+)?generacion\s+(\d+)$"
            ),
        ]

        for pattern in generation_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="find_by_generation",
                    entities={
                        "generation": int(
                            match.group(1)
                        ),
                    },
                    original_text=original_text,
                )
        # -----------------------------------------------------
        # TEAM ACTIONS
        # -----------------------------------------------------

        add_pokemon_patterns = [
            (
                r"^(?:anade|agrega|mete|pon)\s+"
                r"(?:a\s+)?(.+?)\s+"
                r"(?:a|en)\s+mi\s+equipo$"
            ),
            (
                r"^add\s+(.+?)\s+to\s+"
                r"(?:my\s+)?team$"
            ),
        ]

        for pattern in add_pokemon_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="add_team_pokemon",
                    entities={
                        "pokemon": (
                            match.group(1).strip()
                        ),
                    },
                    original_text=original_text,
                )

        item_patterns_team = [
            (
                r"^(?:ponle|dale|equipa)\s+"
                r"(.+?)\s+a\s+(.+)$"
            ),
        ]

        for pattern in item_patterns_team:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="set_team_item",
                    entities={
                        "item": (
                            match.group(1).strip()
                        ),
                        "pokemon": (
                            match.group(2).strip()
                        ),
                    },
                    original_text=original_text,
                )

        nature_patterns = [
            (
                r"^(?:cambia|pon)\s+"
                r"(?:la\s+)?naturaleza\s+"
                r"de\s+(.+?)\s+a\s+(.+)$"
            ),
        ]

        for pattern in nature_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="set_team_nature",
                    entities={
                        "pokemon": (
                            match.group(1).strip()
                        ),
                        "nature": (
                            match.group(2).strip()
                        ),
                    },
                    original_text=original_text,
                )

        level_patterns = [
            (
                r"^(?:pon|sube|cambia)\s+"
                r"(?:a\s+)?(.+?)\s+"
                r"(?:al\s+)?nivel\s+(\d+)$"
            ),
        ]

        for pattern in level_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="set_team_level",
                    entities={
                        "pokemon": (
                            match.group(1).strip()
                        ),
                        "level": int(
                            match.group(2)
                        ),
                    },
                    original_text=original_text,
                )

        move_patterns_team = [
            (
                r"^(?:anade|agrega|ponle)\s+"
                r"(?:el\s+)?movimiento\s+"
                r"(.+?)\s+a\s+(.+)$"
            ),
        ]

        for pattern in move_patterns_team:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="add_team_move",
                    entities={
                        "move": (
                            match.group(1).strip()
                        ),
                        "pokemon": (
                            match.group(2).strip()
                        ),
                    },
                    original_text=original_text,
                )

        legality_patterns = [
            (
                r"^(?:comprueba|revisa|verifica)\s+"
                r"(?:si\s+)?mi\s+equipo\s+"
                r"(?:es\s+)?legal\s+en\s+(.+)$"
            ),
            (
                r"^(?:comprueba|revisa|verifica)\s+"
                r"mi\s+equipo\s+en\s+(.+)$"
            ),
            (
                r"^es\s+legal\s+mi\s+equipo\s+"
                r"en\s+(.+)$"
            ),
            (
                r"^(?:check|validate)\s+"
                r"(?:my\s+)?team\s+"
                r"(?:legality\s+)?in\s+(.+)$"
            ),
         ]

        for pattern in legality_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                game = (
                    match.group(1)
                    .strip()
                    .replace("/", " ")
                )

                game = re.sub(
                    r"\s+",
                    " ",
                    game,
                )

                return AgentIntent(
                    intent="check_team_legality",
                    entities={
                        "game": game,
                    },
                    original_text=original_text,
                )
        
        incomplete_team_patterns = [
         r"^(?:anade|agrega|mete)\s+(.+)$",
         r"^ponle\s+(.+)$",
         r"^cambia\s+la\s+naturaleza$",
         r"^comprueba\s+mi\s+equipo$",
        ]

        for pattern in incomplete_team_patterns:
           if re.match(
            pattern,
            normalized,
         ):
            return AgentIntent(
                intent="ambiguous",
                original_text=original_text,
            )       
        # -----------------------------------------------------
        # TEAM QUERIES
        # -----------------------------------------------------

        team_members_patterns = [
            r"^que\s+pokemon\s+tengo\s+en\s+mi\s+equipo$",
            r"^(?:muestra|muestrame|ensename)\s+mi\s+equipo$",
            r"^cual\s+es\s+mi\s+equipo$",
            r"^(?:show|list)\s+(?:my\s+)?team$",
        ]

        for pattern in team_members_patterns:
            if re.match(
                pattern,
                normalized,
            ):
                return AgentIntent(
                    intent="show_team",
                    original_text=original_text,
                )

        team_weakness_patterns = [
            (
                r"^que\s+debilidades\s+"
                r"tiene\s+mi\s+equipo$"
            ),
            (
                r"^cuales\s+son\s+las\s+"
                r"debilidades\s+de\s+mi\s+equipo$"
            ),
            (
                r"^(?:muestra|muestrame)\s+las\s+"
                r"debilidades\s+de\s+mi\s+equipo$"
            ),
            (
                r"^what\s+are\s+(?:my\s+)?"
                r"team\s+weaknesses$"
            ),
        ]

        for pattern in team_weakness_patterns:
            if re.match(
                pattern,
                normalized,
            ):
                return AgentIntent(
                    intent="team_weaknesses",
                    original_text=original_text,
                )

        team_set_patterns = [
            (
                r"^(?:muestra|muestrame|ensename)\s+"
                r"(?:el\s+)?set\s+de\s+(.+)$"
            ),
            (
                r"^que\s+set\s+tiene\s+(.+)$"
            ),
            (
                r"^show\s+(.+?)\s+set$"
            ),
        ]

        for pattern in team_set_patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                return AgentIntent(
                    intent="show_team_set",
                    entities={
                        "pokemon": (
                            match.group(1).strip()
                        ),
                    },
                    original_text=original_text,
                )
        # -----------------------------------------------------
        # PATRONES GENERICOS
        # ----------------------------------------------------- 

        patterns = [
            r"^(?:busca|buscame|encuentra)\s+(?:a\s+)?(.+)$",
            r"^(?:buscar|encontrar)\s+(?:a\s+)?(.+)$",
            r"^(?:find|search|show)\s+(?:pokemon\s+)?(.+)$",
            r"^pokemon\s+(?:numero\s+)?#?(.+)$",
        ]

        for pattern in patterns:
            match = re.match(
                pattern,
                normalized,
            )

            if match:
                pokemon_query = (
                    match.group(1)
                    .strip()
                )

                return AgentIntent(
                    intent="find_pokemon",
                    entities={
                        "pokemon": pokemon_query,
                    },
                    original_text=original_text,
                )

        if normalized.isdigit():
            return AgentIntent(
                intent="find_pokemon",
                entities={
                    "pokemon": normalized,
                },
                original_text=original_text,
            )

        return AgentIntent(
            intent="unknown",
            original_text=original_text,
        )

    def find_pokemon(
        self,
        intent: AgentIntent,
     ) -> Pokemon | None:
        """Resolve a Pokémon lookup intent."""
        if intent.intent != "find_pokemon":
            return None

        pokemon_query = intent.get(
            "pokemon"
        )

        if pokemon_query is None:
            return None

        return self.pokedex.find_pokemon(
            pokemon_query
        )
    def find_move(
        self,
        intent: AgentIntent,
     ):
        """Resolve a move lookup intent."""
        if intent.intent != "find_move":
            return None

        move_query = intent.get(
            "move"
        )

        if move_query is None:
            return None

        return self.moves.find_move(
            move_query
        )

    def find_ability(
        self,
        intent: AgentIntent,
     ):
        """Resolve an ability lookup intent."""
        if intent.intent != "find_ability":
            return None

        ability_query = intent.get(
            "ability"
        )

        if ability_query is None:
            return None

        return self.abilities.find_ability(
            ability_query
        )

    def find_item(
        self,
        intent: AgentIntent,
     ):
        """Resolve an item lookup intent."""
        if intent.intent != "find_item":
            return None

        item_query = intent.get(
            "item"
        )

        if item_query is None:
            return None

        return self.items.find_item(
            item_query
        )
    def find_by_types(
        self,
        intent: AgentIntent,
     ) -> list[dict[str, int | str]]:
        """Resolve a type browsing intent."""
        if intent.intent != "find_by_types":
            return []

        primary = intent.get(
            "primary_type"
        )

        secondary = intent.get(
            "secondary_type"
        )

        if primary is None:
            return []

        primary = TYPE_ALIASES.get(
            primary,
            primary,
        )

        if secondary is not None:
            secondary = TYPE_ALIASES.get(
                secondary,
                secondary,
            )

        return self.pokedex.find_by_types(
            primary,
            secondary,
        )
    def find_by_generation(
        self,
        intent: AgentIntent,
    ) -> list[dict[str, int | str]]:
        """Resolve a generation browsing intent."""
        if intent.intent != "find_by_generation":
            return []

        generation = intent.get(
            "generation"
        )

        if generation is None:
            return []

        return self.pokedex.find_by_generation(
            generation
        )
    def _find_team_member(
        self,
        team: Team,
        pokemon_query: str,
    ) -> Pokemon | None:
        """Find a Pokémon already present in a team."""
        normalized_query = (
            pokemon_query.strip()
            .lower()
            .replace(" ", "-")
        )

        for member in team.members:
            if (
                member.name == normalized_query
                or str(member.id) == normalized_query
            ):
                return member

        return None

    def apply_team_action(
        self,
        intent: AgentIntent,
        team: Team,
    ) -> tuple[bool, str]:
        """Apply a natural-language action to a team."""
        if intent.intent == "add_team_pokemon":
            pokemon_query = intent.get(
                "pokemon"
            )

            if pokemon_query is None:
                return False, (
                    "No Pokémon was specified."
                )

            return self.teams.add_pokemon(
                team,
                pokemon_query,
            )

        pokemon_query = intent.get(
            "pokemon"
        )

        if pokemon_query is None:
            return False, (
                "No Pokémon was specified."
            )

        member = self._find_team_member(
            team,
            pokemon_query,
        )

        if member is None:
            return False, (
                f"{pokemon_query} is not "
                "in the current team."
            )

        if intent.intent == "set_team_item":
            item = intent.get(
                "item"
            )

            if item is None:
                return False, (
                    "No item was specified."
                )

            return self.teams.set_item(
                team,
                member.id,
                item,
            )

        if intent.intent == "set_team_nature":
            nature = intent.get(
                "nature"
            )

            if nature is None:
                return False, (
                    "No nature was specified."
                )

            return self.teams.set_nature(
                team,
                member.id,
                nature,
            )

        if intent.intent == "set_team_level":
            level = intent.get(
                "level"
            )

            if level is None:
                return False, (
                    "No level was specified."
                )

            return self.teams.set_level(
                team,
                member.id,
                int(level),
            )

        if intent.intent == "add_team_move":
            move = intent.get(
                "move"
            )

            if move is None:
                return False, (
                    "No move was specified."
                )

            return self.teams.add_move(
                team,
                member.id,
                move,
            )

        return False, (
            "This is not a supported team action."
        )
    def check_team_legality(
        self,
        intent: AgentIntent,
        team: Team,
     ) -> TeamLegalityResult | None:
        """Validate a team from a natural-language request."""
        if intent.intent != "check_team_legality":
            return None

        game = intent.get(
            "game"
        )

        if game is None:
            return None

        version_group = self._resolve_game(
            str(game)
        )

        if version_group is None:
            return None

        return self.legality.validate_team(
            team,
            version_group,
        )
    def get_team_members(
        self,
        intent: AgentIntent,
        team: Team,
    ) -> list[Pokemon]:
        """Return the members of the current team."""
        if intent.intent != "show_team":
            return []

        return list(
            team.members
        )
    def get_team_weaknesses(
        self,
        intent: AgentIntent,
        team: Team,
    ) -> dict[str, int]:
        """Return shared weaknesses of the current team."""
        if intent.intent != "team_weaknesses":
            return {}

        return self.teams.get_shared_weaknesses(
            team
        )
    def get_team_set(
        self,
        intent: AgentIntent,
        team: Team,
    ):
        """Return one team member competitive set."""
        if intent.intent != "show_team_set":
            return None

        pokemon_query = intent.get(
            "pokemon"
        )

        if pokemon_query is None:
            return None

        member = self._find_team_member(
            team,
            pokemon_query,
        )

        if member is None:
            return None

        return team.get_set(
            member.id
        )
    def _format_name(
        self,
        value: str,
    ) -> str:
        """Convert API-style names into readable text."""
        return value.replace(
            "-",
            " ",
        ).title()
    def respond(
        self,
        text: str,
        team: Team | None = None,
    ) -> str:
        """Process a natural-language request and return a reply."""
        intent = self.parse_intent(
            text
        )
        if intent.intent == "help":
            return (
                "You can ask me to find Pokémon, moves, abilities "
                "and items; browse Pokémon by type or generation; "
                "add or modify Pokémon in your team; inspect your "
                "team and its weaknesses; or check team legality "
                "for a supported game."
            )

        if intent.intent == "ambiguous":
            return (
                "That request is incomplete or ambiguous. "
                "Please tell me exactly what you want to do, "
                "for example: 'Añade Garchomp a mi equipo', "
                "'Ponle Leftovers a Garchomp' or "
                "'Comprueba si mi equipo es legal en Scarlet Violet'."
            )

        # -----------------------------------------------------
        # POKÉMON
        # -----------------------------------------------------

        if intent.intent == "find_pokemon":
            pokemon = self.find_pokemon(
                intent
            )

            if pokemon is None:
                return (
                    "I could not find that Pokémon."
                )

            pokemon_types = " / ".join(
                self._format_name(
                    pokemon_type
                )
                for pokemon_type
                in pokemon.types
            )

            abilities = ", ".join(
                self._format_name(
                    ability
                )
                for ability
                in pokemon.abilities
            )

            return (
                f"{self._format_name(pokemon.name)} "
                f"is #{pokemon.id} in the National Pokédex. "
                f"Type: {pokemon_types}. "
                f"Abilities: {abilities}."
            )

        # -----------------------------------------------------
        # MOVE
        # -----------------------------------------------------

        if intent.intent == "find_move":
            move = self.find_move(
                intent
            )

            if move is None:
                return (
                    "I could not find that move."
                )

            power = (
                str(move.power)
                if move.power is not None
                else "—"
            )

            accuracy = (
                str(move.accuracy)
                if move.accuracy is not None
                else "—"
            )

            return (
                f"{self._format_name(move.name)} is a "
                f"{self._format_name(move.type)}-type "
                f"{self._format_name(move.damage_class)} move. "
                f"Power: {power}. "
                f"Accuracy: {accuracy}. "
                f"PP: {move.pp}."
            )

        # -----------------------------------------------------
        # ABILITY
        # -----------------------------------------------------

        if intent.intent == "find_ability":
            ability = self.find_ability(
                intent
            )

            if ability is None:
                return (
                    "I could not find that ability."
                )

            effect = (
                ability.effect
                if ability.effect
                else "No effect description is available."
            )

            return (
                f"{self._format_name(ability.name)}: "
                f"{effect}"
            )

        # -----------------------------------------------------
        # ITEM
        # -----------------------------------------------------

        if intent.intent == "find_item":
            item = self.find_item(
                intent
            )

            if item is None:
                return (
                    "I could not find that item."
                )

            effect = (
                item.effect
                if item.effect
                else "No effect description is available."
            )

            return (
                f"{self._format_name(item.name)} "
                f"({self._format_name(item.category)}): "
                f"{effect}"
            )

        # -----------------------------------------------------
        # TYPES
        # -----------------------------------------------------

        if intent.intent == "find_by_types":
            results = self.find_by_types(
                intent
            )

            if not results:
                return (
                    "I could not find Pokémon "
                    "matching those types."
                )

            names = ", ".join(
                self._format_name(
                    str(pokemon["name"])
                )
                for pokemon in results[:20]
            )

            extra = len(results) - 20

            reply = (
                f"I found {len(results)} Pokémon: "
                f"{names}"
            )

            if extra > 0:
                reply += (
                    f", and {extra} more."
                )
            else:
                reply += "."

            return reply

        # -----------------------------------------------------
        # GENERATION
        # -----------------------------------------------------

        if intent.intent == "find_by_generation":
            results = self.find_by_generation(
                intent
            )

            generation = intent.get(
                "generation"
            )

            if not results:
                return (
                    f"I could not find Pokémon "
                    f"for Generation {generation}."
                )

            names = ", ".join(
                self._format_name(
                    str(pokemon["name"])
                )
                for pokemon in results[:20]
            )

            extra = len(results) - 20

            reply = (
                f"Generation {generation} contains "
                f"{len(results)} Pokémon. "
                f"The first results are: {names}"
            )

            if extra > 0:
                reply += (
                    f", and {extra} more."
                )
            else:
                reply += "."

            return reply

        # -----------------------------------------------------
        # TEAM-DEPENDENT REQUESTS
        # -----------------------------------------------------

        team_intents = {
            "add_team_pokemon",
            "set_team_item",
            "set_team_nature",
            "set_team_level",
            "add_team_move",
            "show_team",
            "team_weaknesses",
            "show_team_set",
            "check_team_legality",
        }

        if (
            intent.intent in team_intents
            and team is None
        ):
            return (
                "This request requires a current team."
            )

        # -----------------------------------------------------
        # TEAM ACTIONS
        # -----------------------------------------------------

        if intent.intent in {
            "add_team_pokemon",
            "set_team_item",
            "set_team_nature",
            "set_team_level",
            "add_team_move",
        }:
            success, message = (
                self.apply_team_action(
                    intent,
                    team,
                )
            )

            if success:
                return (
                    f"Done. {message}"
                )

            return (
                f"I could not complete that action. "
                f"{message}"
            )

        # -----------------------------------------------------
        # SHOW TEAM
        # -----------------------------------------------------

        if intent.intent == "show_team":
            members = self.get_team_members(
                intent,
                team,
            )

            if not members:
                return (
                    "Your team is currently empty."
                )

            names = ", ".join(
                (
                    f"#{member.id} "
                    f"{self._format_name(member.name)}"
                )
                for member in members
            )

            return (
                f"Your current team has "
                f"{len(members)} Pokémon: {names}."
            )

        # -----------------------------------------------------
        # TEAM WEAKNESSES
        # -----------------------------------------------------

        if intent.intent == "team_weaknesses":
            weaknesses = (
                self.get_team_weaknesses(
                    intent,
                    team,
                )
            )

            if not weaknesses:
                return (
                    "I did not find any shared weaknesses "
                    "between multiple team members."
                )

            ordered = sorted(
                weaknesses.items(),
                key=lambda entry: (
                    -entry[1],
                    entry[0],
                ),
            )

            summary = ", ".join(
                (
                    f"{self._format_name(pokemon_type)} "
                    f"({count} Pokémon)"
                )
                for pokemon_type, count
                in ordered
            )

            return (
                f"Your shared team weaknesses are: "
                f"{summary}."
            )

        # -----------------------------------------------------
        # SHOW SET
        # -----------------------------------------------------

        if intent.intent == "show_team_set":
            pokemon_set = self.get_team_set(
                intent,
                team,
            )

            pokemon_query = intent.get(
                "pokemon",
                "that Pokémon",
            )

            if pokemon_set is None:
                return (
                    f"{self._format_name(str(pokemon_query))} "
                    "is not in the current team."
                )

            item = (
                self._format_name(
                    pokemon_set.item
                )
                if pokemon_set.item
                else "None"
            )

            ability = (
                self._format_name(
                    pokemon_set.ability
                )
                if pokemon_set.ability
                else "None"
            )

            moves = (
                ", ".join(
                    self._format_name(move)
                    for move in pokemon_set.moves
                )
                if pokemon_set.moves
                else "None"
            )

            return (
                f"{self._format_name(pokemon_set.pokemon.name)} "
                f"— Level {pokemon_set.level}, "
                f"{self._format_name(pokemon_set.nature)} nature, "
                f"Ability: {ability}, "
                f"Item: {item}, "
                f"Moves: {moves}."
            )

        # -----------------------------------------------------
        # LEGALITY
        # -----------------------------------------------------

        if intent.intent == "check_team_legality":
            result = self.check_team_legality(
                intent,
                team,
            )

            if result is None:
                game = intent.get(
                    "game",
                    "",
                )

                return (
                    f"I do not recognize the game "
                    f"'{game}'. Try a supported version group "
                    f"such as Red Blue, Sword Shield or "
                    f"Scarlet Violet."
                )

            game = self._format_name(
                str(
                    intent.get(
                        "game",
                        "selected game",
                    )
                )
            )

            legal_members = sum(
                1
                for member_result
                in result.member_results.values()
                if member_result.is_legal
            )

            illegal_members = (
                len(result.member_results)
                - legal_members
            )

            if result.is_legal:
                status = (
                    f"Your team is legal in {game}."
                )
            else:
                status = (
                    f"Your team is not legal in {game}."
                )

            return (
                f"{status} "
                f"Legal Pokémon: {legal_members}. "
                f"Illegal Pokémon: {illegal_members}. "
                f"Team warnings: {len(result.warnings)}. "
                f"Team errors: {len(result.errors)}."
            )

        # -----------------------------------------------------
        # UNKNOWN
        # -----------------------------------------------------

        return (
            "I did not understand that request yet. "
            "Try asking me to find a Pokémon, move, ability "
            "or item, browse by type or generation, "
            "modify your team, or check team legality."
        )
    def _resolve_game(
        self,
        game: str,
    ) -> str | None:
        """Resolve a natural-language game name."""
        normalized = (
            game.strip()
            .lower()
            .replace("/", " ")
        )

        normalized = re.sub(
            r"\s+",
            " ",
            normalized,
        )

        return GAME_ALIASES.get(
            normalized
        )