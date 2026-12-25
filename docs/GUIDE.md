# 🎲 AI D&D Game - Complete User Guide

Welcome to **AI D&D Game** - an interactive, AI-powered Dungeons & Dragons experience with a tile-based world map, dynamic AI scene generation, and persistent per-campaign saves.

For commands, features, and the full API reference, see the consolidated [../README.md](../README.md). This guide walks you through setup, first playthrough, and advanced usage.

---

## 🚀 Quick Start

### 1. Start the Game Server

```bash
cd /path/to/DnD
python3 game_server.py 8100
```

### 2. Open in Browser

Visit `http://localhost:8100/`. The server also serves the GUI at the root URL.

### 3. Play

1. Move the party with the **D-pad** (⬆⬅📍➡⬇) or arrow keys — unexplored tiles generate new AI scenes (a "Loading..." spinner appears while generation runs)
2. Read the AI narration in the **Scene Description** panel
3. Click an **⚔️ action chip** (🔍 Explore, 👂 Listen, ⚔️ Fight, 🛌 Rest, ...) or type a free-text action and press Enter to send it to the AI DM
4. Toggle the **⛏️ layer button** to view the cave/underground map layer

---

## 🖥️ Interface Overview

The GUI uses a compact three-column layout:

| Column | Contents |
|--------|----------|
| **Left** | 👥 Party — each character card shows HP bar, race, six ability scores (STR/DEX/CON/INT/WIS/CHA), and inventory |
| **Center** | 🗺️ World Map (tile grid + D-pad + Loading spinner) above the 🌍 Scene Description panel (AI narration, viewed-tile box, action chips, interaction textarea) |
| **Right** | 📊 Status (server + AI host connection badges), Save/Load controls, Discovery Log |

### Map Tiles

- **Orange** tile: the party's current position
- **Blue** tiles: discovered scenes (click to view their description — viewing does **not** move the party)
- Movement is **one tile at a time** in the 4 cardinal directions; each cell maps to a terrain from the 36-tile registry ([../tile_registry.py](../tile_registry.py))
- The **underground layer** shows cave/crystal cave/dungeon/mine terrains separately

---

## 🎮 First Playthrough

1. **Explore**: press an arrow key or a D-pad button. The first move generates a new AI-generated scene for the target tile (up to 30 scenes per campaign).
2. **Interact**: type an action in the scene textarea (Enter to send, Shift+Enter for newline) or click an action chip. The AI DM narrates the outcome.
3. **View tiles**: click any discovered tile to read its scene description below the map.
4. **Save**: state auto-saves server-side every 30 seconds; the 💾 Save button also persists to localStorage and the server.

Party HP is displayed from the server-authoritative game state (`games/<campaign>/save_state/state.json`).

---

## 🎲 Campaign Management

Open the ⚙️ Settings modal (gear icon, top-right):

- **AI Connection**: set AI Server URL and model (default: `http://192.168.0.105:11434/v1`, model `qwen4:35b-a3b-q4_K_M`), test the connection, and save
- **Campaigns overview**: lists all saved campaigns and which is active
- **🆕 Start New Campaign**: opens the classic D&D setup form (party name, setting, tone, difficulty, ruleset, alignment, notes, per-character name/class/level/HP/race). Saving writes `games/<party_name>/save_state/state.json` and makes it the active campaign
- **📂 Load Campaign**: per-campaign Load buttons switch the active campaign (the page reloads)
- **🗑️ Delete Campaign**: per-campaign delete with a two-step inline confirmation (click twice)

Campaign save files live under `games/`; the active campaign is tracked in `games/active_campaign.txt`.

---

## 🔗 AI Configuration

The backend proxies scene generation and action narration to an OpenAI-compatible chat endpoint (`POST {aiUrl}/chat/completions`) with a timeout and automatic fallback to rule-based terrain tiles when the host is unreachable.

- **Default host**: `http://192.168.0.105:11434/v1` (Ollama)
- **Default model**: `qwen4:35b-a3b-q4_K_M` (other models on the host: `qwen3.8:27b`, `qwen3.5:9b`)
- **Environment overrides**: `DND_AI_URL` and `DND_AI_MODEL`
- Scene-generation prompts instruct the AI to open its reply with a `TERRAIN: <terrain>` marker so every scene maps to one of the 36 canonical map terrains; the backend parses this marker with a keyword-classification fallback

Test connectivity with the 🧪 Test Connection button in settings, or from the shell:

```bash
curl http://192.168.0.105:11434/api/tags
```

---

## 📡 REST API

See [API.md](./API.md) for the detailed endpoint reference. Quick examples:

```bash
# Game status (party, position, AI connection)
curl http://localhost:8100/api/status

# Move the party one tile (generates a new AI scene when the cell is empty)
curl -X POST http://localhost:8100/api/move -H 'Content-Type: application/json' -d '{"direction":"north"}'

# Narrate a player action
curl -X POST http://localhost:8100/api/action -H 'Content-Type: application/json' \
  -d '{"prompt":"I explore the ancient ruins","scene_context":"a crumbling temple"}'
```

---

## 💡 Tips and Tricks

- **Detailed prompts get better narration**: "I decipher the runic inscription above the gate" beats "explore"
- **Terrain keywords**: use words like "swamp", "crystal cave", "harbor" to steer scene generation
- **Movement is server-authoritative**: the party position lives in the save state, so refreshing the page keeps you where you were
- **Max 30 tiles per campaign** — start a new campaign for a fresh world

---

## 🐛 Troubleshooting

| Problem | Fix |
|---------|-----|
| Server won't start | Check the port is free: `ps aux \| grep game_server.py`; try another port: `python3 game_server.py 9090` |
| GUI blank | Confirm the server responds: `curl http://localhost:8100/`; check browser DevTools console |
| AI scenes slow (~40-90s) | Normal for large models; the Loading spinner indicates generation is in progress. The rule-based fallback engages on timeout |
| AI offline badge red | Verify the host: `curl http://192.168.0.105:11434/api/tags`; check ⚙️ settings URL/model |
| Save state corruption | Validate: `cat games/<campaign>/save_state/state.json \| python3 -m json.tool`; delete via the 🗑️ Delete Campaign menu to start over |

---

## 📚 Related Documentation

- [../README.md](../README.md) — consolidated project documentation (features, commands, tiles, API table)
- [API.md](./API.md) — REST API reference
- [AI_WORKFLOW_GUIDE.md](./AI_WORKFLOW_GUIDE.md) — AI assistant campaign management workflows
- [SESSION_STARTUP_WORKFLOW.md](./SESSION_STARTUP_WORKFLOW.md) — session startup procedures
- [CHARACTER_CREATION_TEMPLATE.md](./CHARACTER_CREATION_TEMPLATE.md) / [NEW_CAMPAIGN_TEMPLATE.md](./NEW_CAMPAIGN_TEMPLATE.md) — templates for new campaigns and characters
- [ADVENTURE_LOG.md](./ADVENTURE_LOG.md) — adventure log format

**Happy D&D-ing! 🎲✨**