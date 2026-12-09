from __future__ import annotations

import json
from pathlib import Path
from pokeagent.repository import PokemonRepository
from pokeagent.models import (
    PokemonSet,
    StatTraining,
    Team,
)


class TeamIOService:
    """Import and export Pokémon teams."""

    def __init__(self) -> None:
        self.repository = PokemonRepository()

    def export_team(
        self,
        team: Team,
     ) -> str:
        """Export a team as formatted JSON."""
        return json.dumps(
            team.to_dict(),
            indent=2,
            ensure_ascii=False,
        )

    def save_team(
        self,
        team: Team,
        path: str | Path,
     ) -> Path:
        """Export a team to a JSON file."""
        output_path = Path(path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        output_path.write_text(
            self.export_team(team),
            encoding="utf-8",
        )

        return output_path

    def _validate_set_data(
        self,
        set_data: object,
     ) -> None:
        """Validate one serialized Pokémon set."""
        if not isinstance(
            set_data,
            dict,
        ):
            raise ValueError(
                "Each team member must be an object."
            )

        pokemon_id = set_data.get(
            "pokemon_id"
        )

        if (
            not isinstance(pokemon_id, int)
            or isinstance(pokemon_id, bool)
            or pokemon_id < 1
        ):
            raise ValueError(
                "Each team member must have "
                "a valid pokemon_id."
            )

        level = set_data.get(
            "level",
            50,
        )

        if (
            not isinstance(level, int)
            or isinstance(level, bool)
            or level < 1
            or level > 100
        ):
            raise ValueError(
                "Level must be between 1 and 100."
            )

        nature = set_data.get(
            "nature",
            "hardy",
        )

        if not isinstance(
            nature,
            str,
        ):
            raise ValueError(
                "Nature must be a string."
            )

        ability = set_data.get(
            "ability"
        )

        if (
            ability is not None
            and not isinstance(
                ability,
                str,
            )
        ):
            raise ValueError(
                "Ability must be a string or null."
            )

        item = set_data.get(
            "item"
        )

        if (
            item is not None
            and not isinstance(
                item,
                str,
            )
        ):
            raise ValueError(
                "Item must be a string or null."
            )

        moves = set_data.get(
            "moves",
            [],
        )

        if not isinstance(
            moves,
            list,
        ):
            raise ValueError(
                "Moves must be a list."
            )

        if not all(
            isinstance(move, str)
            for move in moves
        ):
            raise ValueError(
                "Every move must be a string."
            )

        if len(moves) > 4:
            raise ValueError(
                "A Pokémon cannot have "
                "more than four moves."
            )

        if len(moves) != len(
            set(moves)
        ):
            raise ValueError(
                "A Pokémon set cannot contain "
                "duplicate moves."
            )

        ivs = set_data.get(
            "ivs",
            {},
        )

        evs = set_data.get(
            "evs",
            {},
        )

        if not isinstance(
            ivs,
            dict,
        ):
            raise ValueError(
                "IVs must be an object."
            )

        if not isinstance(
            evs,
            dict,
        ):
            raise ValueError(
                "EVs must be an object."
            )

        training = StatTraining(
            ivs=dict(ivs),
            evs=dict(evs),
        )

        training.validate()

    def import_team(
        self,
        json_text: str,
     ) -> Team:
        """Import a complete team from JSON text."""
        try:
            data = json.loads(
                json_text
            )

        except json.JSONDecodeError as exc:
            raise ValueError(
                "Invalid team JSON."
            ) from exc

        if not isinstance(
            data,
            dict,
        ):
            raise ValueError(
                "Team data must be an object."
            )

        if data.get(
            "format_version"
        ) != 1:
            raise ValueError(
                "Unsupported team format version."
            )

        team_data = data.get(
            "team"
        )

        if not isinstance(
            team_data,
            list,
        ):
            raise ValueError(
                "Invalid team data."
            )

        if len(team_data) > 6:
            raise ValueError(
                "A team cannot contain "
                "more than six Pokémon."
            )

        team = Team()

        imported_ids: set[int] = set()

        for set_data in team_data:
            self._validate_set_data(
                set_data
            )

            pokemon_id = set_data[
                "pokemon_id"
            ]

            if pokemon_id in imported_ids:
                raise ValueError(
                    f"Pokémon #{pokemon_id} "
                    "appears more than once."
                )

            imported_ids.add(
                pokemon_id
            )

            pokemon = (
                self.repository.get_by_id(
                    pokemon_id
                )
            )

            if pokemon is None:
                raise ValueError(
                    f"Pokémon #{pokemon_id} "
                    "could not be found."
                )

            if not team.add(
                pokemon
            ):
                raise ValueError(
                    f"Could not add "
                    f"{pokemon.name} "
                    "to the team."
                )

            pokemon_set = (
                PokemonSet.from_dict(
                    set_data,
                    pokemon,
                )
            )

            team.sets[
                pokemon.id
            ] = pokemon_set

        return team

    def load_team(
        self,
        path: str | Path,
     ) -> Team:
        """Import a team from a JSON file."""
        input_path = Path(
            path
        )

        json_text = input_path.read_text(
            encoding="utf-8"
        )

        return self.import_team(
            json_text
        )
    def export_team_text(
        self,
        team: Team,
     ) -> str:
        """Export a team as readable competitive text."""
        blocks: list[str] = []

        stat_labels = {
            "hp": "HP",
            "attack": "Atk",
            "defense": "Def",
            "special-attack": "SpA",
            "special-defense": "SpD",
            "speed": "Spe",
        }

        for member in team.members:
            pokemon_set = team.get_set(
                member.id
            )

            if pokemon_set is None:
                continue

            pokemon_name = (
                member.name
                .replace("-", " ")
                .title()
            )

            if pokemon_set.item:
                item_name = (
                    pokemon_set.item
                    .replace("-", " ")
                    .title()
                )

                lines = [
                    f"{pokemon_name} @ {item_name}"
                ]
            else:
                lines = [
                    pokemon_name
                ]

            if pokemon_set.ability:
                ability_name = (
                    pokemon_set.ability
                    .replace("-", " ")
                    .title()
                )

                lines.append(
                    f"Ability: {ability_name}"
                )

            lines.append(
                f"Level: {pokemon_set.level}"
            )

            ev_parts = []

            for stat_name, value in (
                pokemon_set.training.evs.items()
            ):
                if value:
                    ev_parts.append(
                        f"{value} "
                        f"{stat_labels.get(stat_name, stat_name)}"
                    )

            if ev_parts:
                lines.append(
                    "EVs: "
                    + " / ".join(ev_parts)
                )

            nature_name = (
                pokemon_set.nature.title()
            )

            lines.append(
                f"{nature_name} Nature"
            )

            iv_parts = []

            for stat_name, value in (
                pokemon_set.training.ivs.items()
            ):
                if value != 31:
                    iv_parts.append(
                        f"{value} "
                        f"{stat_labels.get(stat_name, stat_name)}"
                    )

            if iv_parts:
                lines.append(
                    "IVs: "
                    + " / ".join(iv_parts)
                )

            for move_name in pokemon_set.moves:
                readable_move = (
                    move_name
                    .replace("-", " ")
                    .title()
                )

                lines.append(
                    f"- {readable_move}"
                )

            blocks.append(
                "\n".join(lines)
            )

        return "\n\n".join(
            blocks
        )
    def import_team_text(
        self,
        text: str,
     ) -> Team:
        """Import a team from readable competitive text."""
        if not text.strip():
            raise ValueError(
                "Team text cannot be empty."
            )

        stat_names = {
            "HP": "hp",
            "Atk": "attack",
            "Def": "defense",
            "SpA": "special-attack",
            "SpD": "special-defense",
            "Spe": "speed",
        }

        blocks = [
            block.strip()
            for block in text.strip().split("\n\n")
            if block.strip()
        ]

        if len(blocks) > 6:
            raise ValueError(
                "A team cannot contain more than six Pokémon."
            )

        team = Team()

        for block in blocks:
            lines = [
                line.strip()
                for line in block.splitlines()
                if line.strip()
            ]

            if not lines:
                continue

            # ---------------------------------------------
            # POKÉMON + ITEM
            # ---------------------------------------------

            first_line = lines[0]

            if " @ " in first_line:
                pokemon_name, item_name = (
                    first_line.split(
                        " @ ",
                        1,
                    )
                )

                item = (
                    item_name.strip()
                    .lower()
                    .replace(" ", "-")
                )
            else:
                pokemon_name = first_line
                item = None

            normalized_pokemon_name = (
                pokemon_name.strip()
                .lower()
                .replace(" ", "-")
            )

            pokemon = (
                self.repository.get_by_name(
                    normalized_pokemon_name
                )
            )

            if pokemon is None:
                raise ValueError(
                    f"Pokémon '{pokemon_name}' "
                    "could not be found."
                )

            if not team.add(
                pokemon
            ):
                raise ValueError(
                    f"Could not add "
                    f"{pokemon.name} to the team."
                )

            # ---------------------------------------------
            # DEFAULT SET DATA
            # ---------------------------------------------

            level = 50
            nature = "hardy"
            ability = (
                pokemon.abilities[0]
                if pokemon.abilities
                else None
            )

            moves: list[str] = []

            ivs = {
                stat_name: 31
                for stat_name
                in pokemon.stats
            }

            evs = {
                stat_name: 0
                for stat_name
                in pokemon.stats
            }

            # ---------------------------------------------
            # PARSE SET
            # ---------------------------------------------

            for line in lines[1:]:
                if line.startswith(
                    "Ability:"
                ):
                    ability = (
                        line.removeprefix(
                            "Ability:"
                        )
                        .strip()
                        .lower()
                        .replace(" ", "-")
                    )

                elif line.startswith(
                    "Level:"
                ):
                    level_text = (
                        line.removeprefix(
                            "Level:"
                        )
                        .strip()
                    )

                    try:
                        level = int(
                            level_text
                        )
                    except ValueError as exc:
                        raise ValueError(
                            "Invalid Pokémon level."
                        ) from exc

                elif line.startswith(
                    "EVs:"
                ):
                    ev_text = (
                        line.removeprefix(
                            "EVs:"
                        )
                        .strip()
                    )

                    for part in ev_text.split(
                        " / "
                    ):
                        pieces = (
                            part.strip().split(
                                maxsplit=1
                            )
                        )

                        if len(pieces) != 2:
                            raise ValueError(
                                "Invalid EV format."
                            )

                        value_text, label = pieces

                        if label not in stat_names:
                            raise ValueError(
                                f"Unknown EV stat: "
                                f"{label}."
                            )

                        try:
                            value = int(
                                value_text
                            )
                        except ValueError as exc:
                            raise ValueError(
                                "Invalid EV value."
                            ) from exc

                        evs[
                            stat_names[label]
                        ] = value

                elif line.startswith(
                    "IVs:"
                ):
                    iv_text = (
                        line.removeprefix(
                            "IVs:"
                        )
                        .strip()
                    )

                    for part in iv_text.split(
                        " / "
                    ):
                        pieces = (
                            part.strip().split(
                                maxsplit=1
                            )
                        )

                        if len(pieces) != 2:
                            raise ValueError(
                                "Invalid IV format."
                            )

                        value_text, label = pieces

                        if label not in stat_names:
                            raise ValueError(
                                f"Unknown IV stat: "
                                f"{label}."
                            )

                        try:
                            value = int(
                                value_text
                            )
                        except ValueError as exc:
                            raise ValueError(
                                "Invalid IV value."
                            ) from exc

                        ivs[
                            stat_names[label]
                        ] = value

                elif line.endswith(
                    " Nature"
                ):
                    nature = (
                        line.removesuffix(
                            " Nature"
                        )
                        .strip()
                        .lower()
                    )

                elif line.startswith("- "):
                    move_name = (
                        line[2:]
                        .strip()
                        .lower()
                        .replace(" ", "-")
                    )

                    moves.append(
                        move_name
                    )

            # ---------------------------------------------
            # VALIDATE + CREATE SET
            # ---------------------------------------------

            set_data = {
                "pokemon_id": pokemon.id,
                "level": level,
                "nature": nature,
                "ability": ability,
                "item": item,
                "moves": moves,
                "ivs": ivs,
                "evs": evs,
            }

            self._validate_set_data(
                set_data
            )

            team.sets[
                pokemon.id
            ] = PokemonSet.from_dict(
                set_data,
                pokemon,
            )

        return team