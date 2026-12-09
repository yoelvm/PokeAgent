from pokeagent.models import Pokemon, PokemonSet, Team
from pokeagent.team_io_service import TeamIOService


def make_pokemon(
    pokemon_id: int = 445,
    name: str = "garchomp",
) -> Pokemon:
    return Pokemon(
        id=pokemon_id,
        name=name,
        height=19,
        weight=950,
        base_experience=300,
        types=["dragon", "ground"],
        abilities=["sand-veil", "rough-skin"],
        stats={
            "hp": 108,
            "attack": 130,
            "defense": 95,
            "special-attack": 80,
            "special-defense": 85,
            "speed": 102,
        },
        hidden_abilities=["rough-skin"],
    )


def test_pokemon_set_round_trip() -> None:
    pokemon = make_pokemon()

    original = PokemonSet(
        pokemon=pokemon
    )

    original.level = 50
    original.nature = "jolly"
    original.ability = "rough-skin"
    original.item = "leftovers"
    original.moves = [
        "earthquake",
        "dragon-claw",
    ]

    original.training.evs = {
        "hp": 0,
        "attack": 252,
        "defense": 0,
        "special-attack": 0,
        "special-defense": 4,
        "speed": 252,
    }

    data = original.to_dict()

    restored = PokemonSet.from_dict(
        data,
        pokemon,
    )

    assert restored.level == 50
    assert restored.nature == "jolly"
    assert restored.ability == "rough-skin"
    assert restored.item == "leftovers"
    assert restored.moves == [
        "earthquake",
        "dragon-claw",
    ]
    assert restored.training.evs == (
        original.training.evs
    )


def test_team_to_dict() -> None:
    team = Team()
    pokemon = make_pokemon()

    team.add(pokemon)

    data = team.to_dict()

    assert data["format_version"] == 1
    assert len(data["team"]) == 1
    assert data["team"][0]["pokemon_id"] == 445


def test_export_and_import_json(
    monkeypatch,
) -> None:
    service = TeamIOService()

    pokemon = make_pokemon()

    monkeypatch.setattr(
        service.repository,
        "get_by_id",
        lambda pokemon_id: pokemon,
    )

    team = Team()
    team.add(pokemon)

    pokemon_set = team.get_set(445)

    pokemon_set.item = "leftovers"
    pokemon_set.moves = [
        "earthquake",
    ]

    json_text = service.export_team(
        team
    )

    restored = service.import_team(
        json_text
    )

    assert len(restored.members) == 1
    assert restored.members[0].name == "garchomp"
    assert restored.get_set(445).item == "leftovers"
    assert restored.get_set(445).moves == [
        "earthquake",
    ]


def test_invalid_json_is_rejected() -> None:
    service = TeamIOService()

    try:
        service.import_team(
            "{bad json}"
        )
    except ValueError as exc:
        assert str(exc) == (
            "Invalid team JSON."
        )
    else:
        raise AssertionError(
            "Invalid JSON was accepted."
        )


def test_more_than_six_pokemon_is_rejected() -> None:
    service = TeamIOService()

    json_text = (
        '{"format_version": 1, "team": ['
        '{"pokemon_id": 1},'
        '{"pokemon_id": 2},'
        '{"pokemon_id": 3},'
        '{"pokemon_id": 4},'
        '{"pokemon_id": 5},'
        '{"pokemon_id": 6},'
        '{"pokemon_id": 7}'
        ']}'
    )

    try:
        service.import_team(
            json_text
        )
    except ValueError as exc:
        assert str(exc) == (
            "A team cannot contain more "
            "than six Pokémon."
        )
    else:
        raise AssertionError(
            "Oversized team was accepted."
        )


def test_invalid_evs_are_rejected(
    monkeypatch,
) -> None:
    service = TeamIOService()

    pokemon = make_pokemon(
        25,
        "pikachu",
    )

    monkeypatch.setattr(
        service.repository,
        "get_by_id",
        lambda pokemon_id: pokemon,
    )

    json_text = """
    {
      "format_version": 1,
      "team": [
        {
          "pokemon_id": 25,
          "evs": {
            "hp": 252,
            "attack": 252,
            "speed": 252
          }
        }
      ]
    }
    """

    try:
        service.import_team(
            json_text
        )
    except ValueError as exc:
        assert str(exc) == (
            "Total EVs cannot exceed 510."
        )
    else:
        raise AssertionError(
            "Invalid EVs were accepted."
        )


def test_export_team_text() -> None:
    team = Team()
    pokemon = make_pokemon()

    team.add(pokemon)

    pokemon_set = team.get_set(
        445
    )

    pokemon_set.nature = "jolly"
    pokemon_set.ability = "rough-skin"
    pokemon_set.item = "leftovers"
    pokemon_set.moves = [
        "earthquake",
        "dragon-claw",
    ]

    pokemon_set.training.evs = {
        "hp": 0,
        "attack": 252,
        "defense": 0,
        "special-attack": 0,
        "special-defense": 4,
        "speed": 252,
    }

    text = TeamIOService().export_team_text(
        team
    )

    assert "Garchomp @ Leftovers" in text
    assert "Ability: Rough Skin" in text
    assert "Jolly Nature" in text
    assert "252 Atk" in text
    assert "- Earthquake" in text
    assert "- Dragon Claw" in text


def test_import_team_text(
    monkeypatch,
) -> None:
    service = TeamIOService()

    pokemon = make_pokemon()

    monkeypatch.setattr(
        service.repository,
        "get_by_name",
        lambda name: pokemon,
    )

    text = """
Garchomp @ Leftovers
Ability: Rough Skin
Level: 50
EVs: 252 Atk / 4 SpD / 252 Spe
Jolly Nature
- Earthquake
- Dragon Claw
"""

    team = service.import_team_text(
        text
    )

    pokemon_set = team.get_set(
        445
    )

    assert pokemon_set is not None
    assert pokemon_set.item == "leftovers"
    assert pokemon_set.ability == "rough-skin"
    assert pokemon_set.level == 50
    assert pokemon_set.nature == "jolly"
    assert pokemon_set.moves == [
        "earthquake",
        "dragon-claw",
    ]

    assert pokemon_set.training.evs == {
        "hp": 0,
        "attack": 252,
        "defense": 0,
        "special-attack": 0,
        "special-defense": 4,
        "speed": 252,
    }