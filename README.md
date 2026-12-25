# 🎲 AI D&D Game

An AI-powered interactive Dungeons & Dragons game. Scenes are generated on the fly by a remote AI host (Ollama) as your party explores a tile-based world map, then saved permanently per campaign.

**Quick start:**

```bash
python3 game_server.py 8100
# then open http://localhost:8100/ in your browser
```

---

## Table of Contents

1. [Features](#-features)
2. [Project Structure](#-project-structure)
3. [Quick Start & Commands](#-quick-start--commands)
4. [Playing the Game (GUI)](#-playing-the-game-gui)
5. [AI Host Configuration](#-ai-host-configuration)
6. [Tile System](#-tile-system)
7. [REST API Reference](#-rest-api-reference)
8. [Campaign Management Workflows](#-campaign-management-workflows)
9. [Troubleshooting](#-troubleshooting)
10. [Rebuilding the Game](#-rebuilding-the-game)

---

## ✨ Features

- **AI-generated scenes** — every newly-entered tile is narrated by the remote AI host (default model: `qwen4:35b-a3b-q4_K_M`)
- **Tile-based world map** — 36 terrain tiles (forests, mountains, swamps, cities, villages, dungeons, ports, ...)
- **4-direction movement** — party moves north/south/east/west (D-pad or arrow keys); unexplored tiles generate new AI scenes, explored tiles are revisited
- **Scene interaction text area** — type actions and send them to the AI for narration
- **Persistent world** — scenes, party position, and movement log saved to `games/campaign_one/save_state/state.json`
- **Graceful fallback** — rule-based terrain tiles when the AI host is unreachable

## 📁 Project Structure

```
DnD/
├── README.md               # This file — all documentation consolidated here
├── game_server.py          # Python REST API backend (serves GUI + API)
├── interactive_html.html    # Web GUI (self-contained)
├── tile_registry.py        # 36 terrain tiles + keyword classifier
├── config/ai/              # Base AI settings (base_settings.json)
├── games/
│   ├── active_campaign.txt        # Name of the active campaign
│   ├── campaign_one/save_state/state.json   # Persistent game state
│   └── <party_name>/save_state/state.json  # New campaigns save here
└── docs/                  # Detailed reference docs (API, workflows, templates)
```

## ⚡ Quick Start & Commands

| Command | What it does |
|---------|--------------|
| `python3 game_server.py 8100` | Start the game server (default port 8100) |
| `xdg-open http://localhost:8100/` | Open the GUI manually |
| `curl http://localhost:8100/api/status` | Check server + AI connectivity |
| `curl http://localhost:8100/api/campaigns` | List saved campaigns |

Environment overrides for the AI host:

```bash
DND_AI_URL=http://192.168.0.105:11434/v1 DND_AI_MODEL=qwen4:35b-a3b-q4_K_M python3 game_server.py 8100
```

## 🎮 Playing the Game (GUI)

Open `http://localhost:8100/` (served by the game server). The GUI has:

| Panel / Control | Function |
|-----------------|----------|
| **Party (left sidebar)** | Characters stacked vertically showing full health bars, race, six ability scores (STR/DEX/CON/INT/WIS/CHA), and inventory below each name. Classic characters get default stats/race/inventory from the backend; new campaigns get HP from the creation form |
| **World Map** | Tile grid **above** the scene panel; current tile is orange, discovered tiles blue; ⛏️ button toggles between the above-ground layer and the cave/underground layer |
| **📨 Send to AI** | The scene text area is interaction-only: sends your action to the AI for narration (Enter to send, Shift+Enter = newline) |
| **⚔️ Available actions** | Row of action chips below the scene description (Explore, Look Around, Listen, Fight, Rest, Trade, Cast a Spell, Talk, Perception Check); clicking one fills the interaction box and sends it to the AI DM |
| **Scene Description** | AI narration of the party's location + viewed-tile panel + interaction text area (directly below the map) |
| **D-pad (N/S/E/W)** | Positioned to the right of the map; moves the party one tile; arrow keys also work. A "Loading..." spinner appears below the D-pad while a new scene is being generated |
| **Layer toggle button** | Above the map; switches between above-ground and underground (cave) layers |
| **Status (right sidebar)** | Server connection + live AI host status, Save/Load controls, Discovery Log |
| **Save / Load** | Persist to localStorage + server (`/api/save`) |
| **⚙️ Settings (top-right)** | Compact tabbed modal with sub-menus: 🔗 AI (connection URL/token/model, test), 🎮 GUI (server URL, auto-connect, status indicator), 🎲 Campaigns (overview, 🆕 Start New Campaign, 📂 per-campaign Load, 🗑️ per-campaign two-step delete) |
| **🆕 New Campaign menu** | Full classic D&D setup form: party name (used as the save file name), setting, tone, difficulty, ruleset, alignment, notes, and a party builder (name/class/level/HP/race per member). Saving creates `games/<party_name>/save_state/state.json` and makes it the active campaign |

Movement rules:
- The party moves **one tile at a time** in the 4 cardinal directions (D-pad or arrow keys).
- A new campaign always starts with a **3×3 grid of tiles** centered on the origin, so the map is never blank before the first move.
- Moving into an **unexplored tile** generates a new AI scene (classified to a terrain tile). While generation is running, a **Loading... spinner** appears below the D-pad and disappears when the scene arrives.
- Every AI-generated scene **begins with a `TERRAIN: <name>` marker** naming one of the 36 canonical map terrains; the backend parses this marker to assign the tile's terrain (falling back to keyword classification when the marker is missing).
- Moving into an **explored tile** revisits it instantly.
- **Clicking a tile only views it** — its scene description appears below the map; the party does not move.
- Caves/dungeons/mines live on a separate **underground layer**, toggled with the ⛏️ button.
- Position persists server-side (`party_position` in state.json) and client-side.

## 🔗 AI Host Configuration

Default AI host: **`http://192.168.0.105:11434/v1`** (Ollama, OpenAI-compatible API), default model **`qwen4:35b-a3b-q4_K_M`**.

Three ways to configure (last write wins):
1. **Env vars** at server start: `DND_AI_URL`, `DND_AI_MODEL`
2. **GUI ⚙️ Settings modal** → Test Connection → Save Settings (writes to server via `/api/config`)
3. **State file**: `games/campaign_one/save_state/state.json` keys `aiUrl`, `aiModel`

Available models on the host can be listed with:

```bash
curl http://192.168.0.105:11434/api/tags
```

The backend calls `POST {aiUrl}/chat/completions` for scene generation and action narration, with a timeout and automatic fallback to rule-based tiles.

## 🗺️ Tile System

36 canonical terrain tiles are defined in [tile_registry.py](tile_registry.py) and mirrored in the GUI:

| Terrain | Icon | Terrain | Icon | Terrain | Icon |
|---------|------|---------|------|---------|------|
| plains | 🌾 | desert | 🏜️ | tower | 🗼 |
| forest | 🌲 | swamp | 🐸 | bridge | 🌉 |
| dark forest | 🌑 | coast | 🏖️ | keep | 🏯 |
| mountains | ⛰️ | ocean | 🌊 | mine | ⛏️ |
| hills | 🏔️ | river | 🛶 | port | ⚓ |
| tundra | 🧊 | lake | 🦢 | farm | 🚜 |
| jungle | 🌴 | cave | 🕳️ | graveyard | 🪦 |
| volcano | 🌋 | crystal cave | 💎 | inn | 🍺 |
| ruins | 🏛️ | badlands | 🟥 | market | 🏪 |
| castle | 🏰 | glacier | 🏔️ | campsite | 🏕️ |
| city | 🏙️ | village/town | 🏘️ | oasis | 🌴 |
| dungeon | ⛓️ | temple | 🛕 | | |

The keyword classifier (`classify_terrain`) maps free-text scene descriptions to the nearest terrain (e.g. "misty swamp with a sunken temple" → swamp). The full registry is served at `GET /api/tiles`.

Scene terrain guarantee: the scene-generation prompt instructs the AI host to open its reply with a line formatted as `TERRAIN: <terrain>` using one of the 36 canonical terrain keys. The backend parses that marker first (`extract_terrain` in [game_server.py](game_server.py)) and falls back to keyword classification if the marker is absent or unrecognized, so every scene always maps to a known map tile terrain.

## 📡 REST API Reference

Base URL: `http://localhost:8100` (all responses are JSON; CORS enabled). Full details in [docs/API.md](docs/API.md).

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve the web GUI |
| `/api/scenes` | GET | List all saved scenes |
| `/api/status` | GET | Server status, AI connectivity, party position |
| `/api/tiles` | GET | Terrain tile registry (36 tiles) |
| `/api/generate` | POST | Generate a new AI scene: `{"prompt": "forest"}` |
| `/api/action` | POST | Narrate a player action: `{"prompt": "...", "scene_context": "..."}` |
| `/api/move` | POST | Move party N/S/E/W: `{"direction": "north"}` — creates a new AI tile when unexplored |
| `/api/config` | POST | Update AI connection: `{"aiUrl": "...", "aiModel": "..."}` |
| `/api/save` | POST | Persist scenes/party from the client |
| `/api/campaigns` | GET | List saved campaigns + active one |
| `/api/campaign/new` | POST | Create a campaign from the GUI form (saves under the party name) |
| `/api/campaign/switch` | POST | Activate an existing campaign |
| `/api/campaign/delete` | POST | Remove all save data for a campaign |

Quick smoke test:

```bash
curl http://localhost:8100/api/status
curl -X POST http://localhost:8100/api/move -H "Content-Type: application/json" -d '{"direction":"north"}'
```

## 📚 Campaign Management Workflows

Detailed workflow docs live in [docs/](docs/):

| Doc | Purpose |
|-----|---------|
| [docs/GUIDE.md](docs/GUIDE.md) | Full user guide (installation, first playthrough, tips) |
| [docs/API.md](docs/API.md) | Complete REST API reference with examples |
| [docs/GAME_DESIGN_TEMPLATE.md](docs/GAME_DESIGN_TEMPLATE.md) | Build-from-scratch design specification: architecture, data shapes, prompts, API, GUI, acceptance criteria |
| [docs/AI_WORKFLOW_GUIDE.md](docs/AI_WORKFLOW_GUIDE.md) | AI-assistant workflows: campaign creation, character management, session tracking |
| [docs/SESSION_STARTUP_WORKFLOW.md](docs/SESSION_STARTUP_WORKFLOW.md) | Decision tree for starting/continuing sessions |
| [docs/CHARACTER_CREATION_TEMPLATE.md](docs/CHARACTER_CREATION_TEMPLATE.md) | Consistent character creation steps |
| [docs/NEW_CAMPAIGN_TEMPLATE.md](docs/NEW_CAMPAIGN_TEMPLATE.md) | New campaign creation (API-driven, with manual fallback) |
| [docs/ADVENTURE_LOG.md](docs/ADVENTURE_LOG.md) | Session log format |

**New campaign checklist:** start the server → `POST /api/campaign/new` (or use the GUI's 🆕 Start New Campaign form) → the server creates `games/<party_name>/save_state/state.json`, activates it, and normalizes party stats → play. See [docs/NEW_CAMPAIGN_TEMPLATE.md](docs/NEW_CAMPAIGN_TEMPLATE.md).

## 🐛 Troubleshooting

| Symptom | Fix |
|---------|-----|
| GUI shows "⚠️ Offline" | Server not running → `python3 game_server.py 8100` |
| Scenes never AI-generate | Check host reachable: `curl http://192.168.0.105:11434/api/tags`; verify `aiUrl` in ⚙️ Settings; server falls back to rule-based tiles |
| Port already in use | Start on another port: `python3 game_server.py 9090` |
| Stale world state | Delete/reset `games/campaign_one/save_state/state.json` (server recreates defaults) |
| Config modal empty | Open ⚙️ Settings, fill AI URL/model, Save Settings |

## 🔁 Rebuilding the Game

To recreate this game from scratch — e.g. in a new language, framework, or as a fork — use [docs/GAME_DESIGN_TEMPLATE.md](docs/GAME_DESIGN_TEMPLATE.md). It is a complete implementation-independent specification: vision and hard constraints, architecture and data-flow diagrams, all data shapes (scene, campaign state, terrain registry), the exact AI prompts, the full API contract, GUI layout/interaction rules, non-functional requirements, and a testable acceptance-criteria checklist.

---

*Server runs on port 8100 by default. Enjoy the adventure! 🎲*
