from pokeagent.agent_service import AgentService
from pokeagent.models import Pokemon, Team


def make_pokemon(
    pokemon_id: int = 445,
    name: str = "garchomp",
) -> Pokemon:
    """Create a Pokémon for agent tests."""
    return Pokemon(
        id=pokemon_id,
        name=name,
        height=19,
        weight=950,
        base_experience=300,
        types=[
            "dragon",
            "ground",
        ],
        abilities=[
            "sand-veil",
            "rough-skin",
        ],
        stats={
            "hp": 108,
            "attack": 130,
            "defense": 95,
            "special-attack": 80,
            "special-defense": 85,
            "speed": 102,
        },
        hidden_abilities=[
            "rough-skin",
        ],
    )


def test_parse_pokemon_lookup() -> None:
    service = AgentService()

    intent = service.parse_intent(
        "Busca a Garchomp"
    )

    assert intent.intent == "find_pokemon"
    assert intent.get("pokemon") == "garchomp"


def test_parse_move_lookup() -> None:
    service = AgentService()

    intent = service.parse_intent(
        "Busca el movimiento Earthquake"
    )

    assert intent.intent == "find_move"
    assert intent.get("move") == "earthquake"


def test_parse_ability_and_item_lookup() -> None:
    service = AgentService()

    ability_intent = service.parse_intent(
        "Muestrame la habilidad Rough Skin"
    )

    item_intent = service.parse_intent(
        "Que hace Leftovers"
    )

    assert ability_intent.intent == "find_ability"
    assert (
        ability_intent.get("ability")
        == "rough skin"
    )

    assert item_intent.intent == "find_item"
    assert item_intent.get("item") == "leftovers"


def test_parse_type_query() -> None:
    service = AgentService()

    intent = service.parse_intent(
        "Que Pokemon son agua y hielo"
    )

    assert intent.intent == "find_by_types"
    assert intent.get("primary_type") == "agua"
    assert intent.get("secondary_type") == "hielo"


def test_parse_generation_query() -> None:
    service = AgentService()

    intent = service.parse_intent(
        "Enseñame la generacion 4"
    )

    assert intent.intent == "find_by_generation"
    assert intent.get("generation") == 4


def test_parse_team_actions() -> None:
    service = AgentService()

    add_intent = service.parse_intent(
        "Añade Garchomp a mi equipo"
    )

    item_intent = service.parse_intent(
        "Ponle Leftovers a Garchomp"
    )

    nature_intent = service.parse_intent(
        "Cambia la naturaleza de Garchomp a Jolly"
    )

    move_intent = service.parse_intent(
        "Añade el movimiento Earthquake a Garchomp"
    )

    assert add_intent.intent == "add_team_pokemon"
    assert add_intent.get("pokemon") == "garchomp"

    assert item_intent.intent == "set_team_item"
    assert item_intent.get("item") == "leftovers"
    assert item_intent.get("pokemon") == "garchomp"

    assert nature_intent.intent == "set_team_nature"
    assert nature_intent.get("pokemon") == "garchomp"
    assert nature_intent.get("nature") == "jolly"

    assert move_intent.intent == "add_team_move"
    assert move_intent.get("move") == "earthquake"
    assert move_intent.get("pokemon") == "garchomp"


def test_help_and_ambiguous_requests() -> None:
    service = AgentService()

    help_intent = service.parse_intent(
        "Ayuda"
    )

    ambiguous_intent = service.parse_intent(
        "Añade Pikachu"
    )

    assert help_intent.intent == "help"
    assert ambiguous_intent.intent == "ambiguous"


def test_responds_to_pokemon_lookup(
    monkeypatch,
) -> None:
    service = AgentService()

    pokemon = make_pokemon()

    monkeypatch.setattr(
        service.pokedex,
        "find_pokemon",
        lambda query: pokemon,
    )

    response = service.respond(
        "Busca a Garchomp"
    )

    assert "Garchomp" in response
    assert "#445" in response
    assert "Dragon / Ground" in response
    assert "Sand Veil" in response


def test_team_action_updates_current_team(
    monkeypatch,
) -> None:
    service = AgentService()
    team = Team()

    pokemon = make_pokemon()

    monkeypatch.setattr(
        service.teams.pokedex,
        "find_pokemon",
        lambda query: pokemon,
    )

    response = service.respond(
        "Añade Garchomp a mi equipo",
        team,
    )

    assert response.startswith("Done.")
    assert len(team.members) == 1
    assert team.members[0].name == "garchomp"
    assert team.get_set(445) is not None


def test_show_team_and_pokemon_set() -> None:
    service = AgentService()
    team = Team()

    pokemon = make_pokemon()

    team.add(
        pokemon
    )

    pokemon_set = team.get_set(
        445
    )

    pokemon_set.nature = "jolly"
    pokemon_set.item = "leftovers"
    pokemon_set.moves = [
        "earthquake",
    ]

    team_response = service.respond(
        "Muestrame mi equipo",
        team,
    )

    set_response = service.respond(
        "Muestrame el set de Garchomp",
        team,
    )

    assert "Garchomp" in team_response
    assert "#445" in team_response

    assert "Garchomp" in set_response
    assert "Jolly" in set_response
    assert "Leftovers" in set_response
    assert "Earthquake" in set_response


def test_unknown_game_is_handled() -> None:
    service = AgentService()
    team = Team()

    response = service.respond(
        (
            "Comprueba si mi equipo es legal "
            "en Pokemon Deluxe"
        ),
        team,
    )

    assert "do not recognize the game" in response
    assert "pokemon deluxe" in response
    assert "Scarlet Violet" in response


def test_invalid_level_does_not_modify_set() -> None:
    service = AgentService()
    team = Team()

    pokemon = make_pokemon()

    team.add(
        pokemon
    )

    response = service.respond(
        "Pon Garchomp al nivel 500",
        team,
    )

    pokemon_set = team.get_set(
        445
    )

    assert (
        "Level must be between 1 and 100"
        in response
    )

    assert pokemon_set.level == 50


def test_unknown_request_returns_fallback() -> None:
    service = AgentService()

    response = service.respond(
        "Hola, cuentame un chiste"
    )

    assert (
        "I did not understand that request yet"
        in response
    )
def test_resolve_scarlet_violet_alias() -> None:
    service = AgentService()

    assert (
        service._resolve_game(
            "Scarlet Violet"
        )
        == "scarlet-violet"
    )


def test_resolve_legends_arceus_alias() -> None:
    service = AgentService()

    assert (
        service._resolve_game(
            "Legends Arceus"
        )
        == "legends-arceus"
    )


def test_resolve_lets_go_alias() -> None:
    service = AgentService()

    assert (
        service._resolve_game(
            "Let's Go Pikachu / Eevee"
        )
        == "lets-go-pikachu-lets-go-eevee"
    )