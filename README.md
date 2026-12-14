# PokeAgent

PokeAgent is a modular Pokémon Pokédex project built with Python.

The project currently focuses on the original 151 Kanto Pokémon and provides a command-line interface for searching and filtering Pokémon using locally stored data.

This project is designed as a foundation for future features such as a visual web interface, additional Pokémon generations, team building, legality tools, and AI-powered agent capabilities.

## Features

- Search Pokémon by name
- Search Pokémon by National Pokédex number
- List Pokémon by type
- Filter Pokémon by type and minimum base stat
- Display height and weight in readable units
- Display abilities and base stats
- National Pokédex
- Data obtained from PokéAPI
- Automated tests with pytest
- Modular architecture prepared for future expansion
- Visual web interface built with Streamlit
- Official Pokémon artwork
- Browse Kanto Pokémon visually by type
- Open Pokémon detail cards directly from type results
- Colored Pokémon type badges
- Visual base-stat bars and total base stats
- Kanto evolution chains
- Evolution data filtered to the all Pokémons
- Pokémon type weaknesses, resistances and immunities
- Dual-type defensive effectiveness calculations
- Pokémon move data
- Move type, power, accuracy, PP and damage class
- Game-specific Pokémon learnsets
- Learnset filtering by game and learning method
- Pokémon item data
- Item categories and effects
- Item sprites
- Item search by name or PokéAPI ID
- User-friendly item search with spaces or hyphens
- Tabbed web navigation for Pokédex, moves and items
- Independent move search
- More natural searches using spaces in names
- Clear controls for Pokémon, moves and items
- Improved web error handling
- Pokémon Team Builder
- Add and remove Pokémon from teams
- Six-Pokémon team limit
- Duplicate Pokémon prevention
- Team defensive type analysis
- Shared weakness detection
- Pokémon ability data
- Ability effects and generation information
- Independent ability search
- Natural ability searches with spaces
- Hidden Ability detection
- Detailed ability information in Pokémon profiles
- Pokémon nature modifiers
- IV and EV configuration
- IV validation from 0 to 31
- EV validation up to 252 per stat and 510 total
- Level-based Pokémon stat calculation
- Nature-aware final stat calculation
- Competitive stat builder
- Pokémon game version-group data
- Generation and version-group information
- Pokémon availability checks by game
- Natural game searches such as `red blue` and `scarlet violet`
- Game version membership checks
- National Pokédex support beyond the all Pokémons
- Lightweight National Pokédex index
- Dynamic PokéAPI loading for non-local Pokémon
- Remote Pokémon caching
- Search by National Pokédex name or ID
- National Pokédex browsing by one or two types
- Dual-type intersection searches
- Browse Pokémon by generation
- Support for Generations I through IX
- Advanced Team Builder
- Independent competitive set for each team member
- Ability selection per Pokémon
- Held item support
- Up to four moves per Pokémon
- Move compatibility validation
- Persistent level and nature
- Persistent IV and EV training
- Competitive stat calculation from saved sets
- Team member set persistence when switching between Pokémon
- Pokémon set legality engine
- Game-specific Pokémon availability validation
- Version-group move legality checks
- Ability validation
- Held item validation
- Level, IV and EV legality checks
- Duplicate and excessive move detection
- Complete Pokémon set validation
- Complete team legality validation
- Error and warning severity system
- Team import and export
- JSON team export
- JSON team import with validation
- Human-readable competitive team export
- Human-readable team import
- Team format versioning
- Validation for malformed imports
- Full competitive set restoration
- Natural-language PokeAgent assistant
- Pokémon lookup through conversational requests
- Move, ability and item lookup
- Type and generation browsing through natural language
- Team Builder actions through chat
- Team inspection and shared weakness queries
- Team legality checks through natural language
- Help and ambiguity handling
- Conversational responses for supported requests
### Final cleanup and stabilization

- Centralized shared constants and game aliases
- Improved game alias resolution
- Added support for Legends: Arceus and Let's Go aliases
- Removed unused imports
- Improved Python 3.11 compatibility
- Reviewed error handling across services
- Verified the full Streamlit interface
- Expanded the automated test suite to 98 tests

## Requirements

- Python 3.11 or newer

## Installation

Clone the repository and enter the project directory.

Install PokeAgent and its development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Running PokeAgent

Start the interactive Pokédex with:

```bash
pokeagent
```

You should see:

```text
PokeAgent - Kanto Pokedex
Search by Pokemon name or Pokedex number.
Type 'q' to quit.

Search Pokemon:
```
## Web Interface

PokeAgent also includes a visual Streamlit interface.

Start it with:

```bash
python -m streamlit run src/pokeagent/web.py
```

The web interface currently supports:

- Search by Pokémon name or National Pokédex number
- Official Pokémon artwork
- Browse Pokémon by type
- Interactive Pokémon selection
- Type badges
- Height, weight and base experience
- Visual base-stat indicators
- Total base stats
- Pokémon evolution chains
- Visual type-effectiveness information
- Weakness, resistance and immunity multipliers
- Pokémon move tables
- Game selector for learnsets
- Learning-method filters
- Level-up, machine and tutor move data
- Item search
- Item artwork
- Item category and effect information
- Separate Pokédex, Moves and Items tabs
- Direct move lookup
- User-friendly searches such as `Mr Mime`, `thunder wave` and `rare candy`
- Clear-selection controls
- Friendly API error messages
- Team Builder tab
- Pokémon team cards with artwork and type badges
- Remove individual team members
- Clear the full team
- Defensive type analysis
- Shared weakness warnings
- Abilities tab
- Direct ability lookup
- Expandable ability details in Pokémon profiles
- Hidden Ability labels
- Ability generation and effect information
- Team Builder stat configuration
- Level selector
- Nature selector
- IV and EV editors
- Live calculated Pokémon stats
- EV usage meter and limit warnings
- Games tab
- Direct version-group lookup
- Generation and version display
- Pokémon game availability selector
- Availability messages inside Pokémon profiles
- National Pokédex search
- Dual-type Pokémon filtering
- National type result tables
- Browse by generation
- Open Pokémon directly from type and generation results
- Advanced Set Builder
- Ability selector
- Held Item editor
- Level and Nature controls
- Persistent IV and EV editor
- Calculated competitive stats
- Four-move set editor
- Invalid and duplicate move protection
- Team legality checker
- Game selector for legality validation
- Legal / Illegal status per Pokémon
- Team-level legality summary
- Error and warning counters
- Expandable legality details for each team member
- Export Team button
- Export Team Text button
- View / Copy Team Text
- Import JSON team files
- Paste and import readable team text
- Restore Pokémon, abilities, items, levels, natures, IVs, EVs and moves
- Dedicated Agent chat tab
- Natural-language Pokémon queries
- Natural-language Team Builder controls
- Shared state between Agent and Team Builder
- Conversational legality checks
- Chat history during the current session

## Commands

### Search by name

```text
pikachu
```

### Search by Pokédex number

```text
25
```

### Search by type

```text
type electric
```

### Filter by type and minimum base stat

Syntax:

```text
stat <type> <stat> <minimum>
```

Example:

```text
stat electric speed 120
```

This returns Electric-type Pokémon with a base Speed of at least 120.

### Show help

```text
help
```

You can also use:

```text
h
?
```

### Quit

```text
q
```

The following commands also exit PokeAgent:

```text
quit
exit
```

## Example

```text
Search Pokemon: pikachu

#025 Pikachu
Type: Electric
Height: 0.4 m
Weight: 6.0 kg
Abilities: Static, Lightning Rod
Base stats:
  Hp: 35
  Attack: 55
  Defense: 40
  Special Attack: 50
  Special Defense: 50
  Speed: 90
```

## Project Structure

```text
PokeAgent/
├── data/
│   └── kanto.json
├── src/
│   └── pokeagent/
│       ├── __init__.py
│       ├── api.py
│       ├── cli.py
│       ├── kanto.py
│       ├── models.py
│       ├── repository.py
│       └── service.py
├── tests/
│   ├── test_cli.py
│   ├── test_models.py
│   ├── test_repository.py
│   └── test_service.py
├── .gitignore
├── LICENSE
├── pyproject.toml
└── README.md
```

## Architecture

PokeAgent separates responsibilities into several layers:

- `api.py` communicates with PokéAPI.
- `kanto.py` builds the local Kanto dataset.
- `models.py` defines the Pokémon data model.
- `repository.py` loads and queries the local Pokédex.
- `service.py` provides higher-level search operations.
- `cli.py` provides the interactive command-line interface.

This separation allows future interfaces and agents to reuse the same core logic.

## Running Tests

Run the complete automated test suite with:

```bash
python -m pytest -q
```

The current automated test suite contains 14 tests.

## Data

The National Pokédex contains Pokémon with National Pokédex IDs:

```text
#001 Bulbasaur
...
#1025 Pecharunt
```

Pokémon data is sourced from PokéAPI and simplified before being stored locally.

> Note: PokeAgent currently uses modern PokéAPI metadata for the 151 Kanto species. This means some information, such as abilities or modern typings, may differ from the original Generation I game mechanics. Now have all pokemons.


## Roadmap

Planned future improvements include:


## License

This project is licensed under the MIT License.

## Disclaimer

Pokémon and Pokémon character names are trademarks of Nintendo, Game Freak, and The Pokémon Company.

PokeAgent is an independent educational project and is not affiliated with or endorsed by Nintendo, Game Freak, or The Pokémon Company.
