from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Pokemon:
    """Represent a Pokémon stored in the local Pokédex."""

    id: int
    name: str
    height: int
    weight: int
    base_experience: int | None
    types: list[str]
    abilities: list[str]
    stats: dict[str, int]
    
    image_url: str | None = None
    evolutions: list[str] = field(default_factory=list)
    hidden_abilities: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Pokemon:
        """Create a Pokémon from Pokédex JSON data."""
        return cls(
            id=data["id"],
            name=data["name"],
            height=data["height"],
            weight=data["weight"],
            base_experience=data["base_experience"],
            types=data["types"],
            abilities=data["abilities"],
            hidden_abilities=data.get("hidden_abilities", []),
            stats=data["stats"],
            image_url=data.get("image_url"),
            evolutions=data.get("evolutions", []),
        )

    @property
    def height_m(self) -> float:
        """Return the Pokémon height in metres."""
        return self.height / 10

    @property
    def weight_kg(self) -> float:
        """Return the Pokémon weight in kilograms."""
        return self.weight / 10
@dataclass
class Move:
    """Represent a Pokémon move."""

    id: int
    name: str
    type: str
    power: int | None
    accuracy: int | None
    pp: int | None
    damage_class: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Move:
        """Create a move from PokéAPI data."""
        return cls(
            id=data["id"],
            name=data["name"],
            type=data["type"]["name"],
            power=data["power"],
            accuracy=data["accuracy"],
            pp=data["pp"],
            damage_class=data["damage_class"]["name"],
        )
@dataclass
class LearnsetEntry:
    """Represent how a Pokémon learns a move in a game version group."""

    move_name: str
    version_group: str
    method: str
    level_learned_at: int
@dataclass
class LearnsetMove:
    """Represent a move together with how a Pokémon learns it."""

    move: Move
    version_group: str
    method: str
    level_learned_at: int
@dataclass
class Item:
    """Represent a Pokémon item."""

    id: int
    name: str
    category: str
    effect: str
    image_url: str | None
    prices: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Item:
        """Create an item from PokéAPI data."""
        english_effect = next(
            (
                entry["short_effect"]
                for entry in data.get("effect_entries", [])
                if entry["language"]["name"] == "en"
            ),
            "",
        )

        return cls(
            id=data["id"],
            name=data["name"],
            category=data["category"]["name"],
            effect=english_effect,
            image_url=data.get("sprites", {}).get("default"),
            prices=data.get("prices", []),
        )
@dataclass
class Team:
    """Represent a Pokémon team."""

    members: list[Pokemon] = field(
        default_factory=list
    )

    sets: dict[int, PokemonSet] = field(
        default_factory=dict
    )

    @property
    def is_full(self) -> bool:
        """Return whether the team already has six Pokémon."""
        return len(self.members) >= 6

    def add(
        self,
        pokemon: Pokemon,
    ) -> bool:
        """Add a Pokémon and create its competitive set."""
        if self.is_full:
            return False

        if any(
            member.id == pokemon.id
            for member in self.members
        ):
            return False

        self.members.append(
            pokemon
        )

        self.sets[pokemon.id] = PokemonSet(
            pokemon=pokemon
        )

        return True

    def remove(
        self,
        pokemon_id: int,
    ) -> bool:
        """Remove a Pokémon and its competitive set."""
        for index, member in enumerate(
            self.members
        ):
            if member.id == pokemon_id:
                del self.members[index]

                self.sets.pop(
                    pokemon_id,
                    None,
                )

                return True

        return False

    def get_set(
        self,
        pokemon_id: int,
    ) -> PokemonSet | None:
        """Return the competitive set for a team member."""
        return self.sets.get(
            pokemon_id
        )
        
    def to_dict(self) -> dict[str, Any]:
        """Convert the complete team to serializable data."""
        serialized_sets = []

        for member in self.members:
            pokemon_set = self.get_set(
                member.id
            )

            if pokemon_set is None:
                raise ValueError(
                    f"{member.name} does not have "
                    "an associated Pokémon set."
                )

            serialized_sets.append(
                pokemon_set.to_dict()
            )

        return {
            "format_version": 1,
            "team": serialized_sets,
        }

    def clear(self) -> None:
        """Remove all Pokémon and their sets."""
        self.members.clear()
        self.sets.clear()
@dataclass
class Ability:
    """Represent a Pokémon ability."""

    id: int
    name: str
    generation: str
    effect: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Ability:
        """Create an ability from PokéAPI data."""
        english_effect = next(
            (
                entry["short_effect"]
                for entry in data.get("effect_entries", [])
                if entry["language"]["name"] == "en"
            ),
            "",
        )

        return cls(
            id=data["id"],
            name=data["name"],
            generation=data["generation"]["name"],
            effect=english_effect,
        )

@dataclass
class StatTraining:
    """Represent IVs and EVs for a Pokémon."""

    ivs: dict[str, int] = field(default_factory=dict)
    evs: dict[str, int] = field(default_factory=dict)

    def validate(self) -> None:
        """Validate IV and EV limits."""
        for stat_name, value in self.ivs.items():
            if value < 0 or value > 31:
                raise ValueError(
                    f"IV for {stat_name} must be between 0 and 31."
                )

        for stat_name, value in self.evs.items():
            if value < 0 or value > 252:
                raise ValueError(
                    f"EV for {stat_name} must be between 0 and 252."
                )

        total_evs = sum(self.evs.values())

        if total_evs > 510:
            raise ValueError(
                "Total EVs cannot exceed 510."
            )

@dataclass
class PokemonSet:
    """Represent the competitive set of a team member."""

    pokemon: Pokemon
    level: int = 50
    nature: str = "hardy"
    ability: str | None = None
    item: str | None = None
    moves: list[str] = field(default_factory=list)
    training: StatTraining = field(
        default_factory=StatTraining
    )

    def __post_init__(self) -> None:
        """Set sensible competitive defaults."""
        if (
            self.ability is None
            and self.pokemon.abilities
        ):
            self.ability = (
                self.pokemon.abilities[0]
            )

        if not self.training.ivs:
            self.training.ivs = {
                stat_name: 31
                for stat_name
                in self.pokemon.stats
            }

        if not self.training.evs:
            self.training.evs = {
                stat_name: 0
                for stat_name
                in self.pokemon.stats
            }
    def to_dict(self) -> dict[str, Any]:
        """Convert the Pokémon set to serializable data."""
        return {
            "pokemon_id": self.pokemon.id,
            "level": self.level,
            "nature": self.nature,
            "ability": self.ability,
            "item": self.item,
            "moves": list(self.moves),
            "ivs": dict(self.training.ivs),
            "evs": dict(self.training.evs),
        }

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
        pokemon: Pokemon,
    ) -> PokemonSet:
        """Create a Pokémon set from serialized data."""
        training = StatTraining(
            ivs=dict(
                data.get("ivs", {})
            ),
            evs=dict(
                data.get("evs", {})
            ),
        )

        return cls(
            pokemon=pokemon,
            level=data.get(
                "level",
                50,
            ),
            nature=data.get(
                "nature",
                "hardy",
            ),
            ability=data.get(
                "ability",
            ),
            item=data.get(
                "item",
            ),
            moves=list(
                data.get(
                    "moves",
                    [],
                )
            ),
            training=training,
        )

@dataclass
class LegalityIssue:
    """Represent one legality problem or warning."""

    severity: str
    code: str
    message: str


@dataclass
class LegalityResult:
    """Represent the legality result for a Pokémon set."""

    issues: list[LegalityIssue] = field(
        default_factory=list
    )

    @property
    def is_legal(self) -> bool:
        """Return True when no legality errors exist."""
        return not any(
            issue.severity == "error"
            for issue in self.issues
        )

    @property
    def errors(self) -> list[LegalityIssue]:
        """Return legality errors."""
        return [
            issue
            for issue in self.issues
            if issue.severity == "error"
        ]

    @property
    def warnings(self) -> list[LegalityIssue]:
        """Return legality warnings."""
        return [
            issue
            for issue in self.issues
            if issue.severity == "warning"
        ]

    def add_error(
        self,
        code: str,
        message: str,
    ) -> None:
        """Add a legality error."""
        self.issues.append(
            LegalityIssue(
                severity="error",
                code=code,
                message=message,
            )
        )

    def add_warning(
        self,
        code: str,
        message: str,
     ) -> None:
        """Add a legality warning."""
        self.issues.append(
            LegalityIssue(
                severity="warning",
                code=code,
                message=message,
            )
        )

@dataclass
class TeamLegalityResult:
    """Represent the legality result for a complete team."""

    member_results: dict[int, LegalityResult] = field(
        default_factory=dict
    )

    issues: list[LegalityIssue] = field(
        default_factory=list
    )

    @property
    def is_legal(self) -> bool:
        """Return True when the team has no legality errors."""
        team_has_errors = any(
            issue.severity == "error"
            for issue in self.issues
        )

        members_are_legal = all(
            result.is_legal
            for result in self.member_results.values()
        )

        return (
            not team_has_errors
            and members_are_legal
        )

    @property
    def errors(self) -> list[LegalityIssue]:
        """Return team-level legality errors."""
        return [
            issue
            for issue in self.issues
            if issue.severity == "error"
        ]

    @property
    def warnings(self) -> list[LegalityIssue]:
        """Return team-level legality warnings."""
        return [
            issue
            for issue in self.issues
            if issue.severity == "warning"
        ]

    def add_error(
        self,
        code: str,
        message: str,
    ) -> None:
        """Add a team-level legality error."""
        self.issues.append(
            LegalityIssue(
                severity="error",
                code=code,
                message=message,
            )
        )

    def add_warning(
        self,
        code: str,
        message: str,
    ) -> None:
        """Add a team-level legality warning."""
        self.issues.append(
            LegalityIssue(
                severity="warning",
                code=code,
                message=message,
            )
        )
@dataclass
class GameVersionGroup:
    """Represent a Pokémon game version group."""

    id: int
    name: str
    generation: str
    versions: list[str]

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
    ) -> GameVersionGroup:
        """Create a version group from PokéAPI data."""
        return cls(
            id=data["id"],
            name=data["name"],
            generation=data["generation"]["name"],
            versions=[
                version["name"]
                for version in data["versions"]
            ],
        )
@dataclass
class AgentIntent:
    """Represent a structured natural-language agent request."""

    intent: str
    entities: dict[str, Any] = field(
        default_factory=dict
    )
    original_text: str = ""

    def get(
        self,
        key: str,
        default: Any = None,
    ) -> Any:
        """Return one extracted entity."""
        return self.entities.get(
            key,
            default,
        )
    