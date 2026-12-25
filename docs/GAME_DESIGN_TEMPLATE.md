# 🏗️ Game Design Template: AI D&D Game (Build-From-Scratch Specification)

This document is a complete, implementation-independent design specification for the AI D&D Game. An AI assistant (or engineer) given only this document should be able to recreate the game from scratch, then verify it against the acceptance criteria in the final section.

It is written in four layers:
1. **Vision & Constraints** — what the game is and the rules it must obey
2. **Architecture** — components, data flows, and invariants
3. **Detailed Specifications** — every screen, endpoint, data shape, and prompt
4. **Acceptance Criteria** — a testable checklist to confirm a rebuild is correct

---

## 1. Vision & Constraints

**Concept:** A single-player, AI-narrated Dungeons & Dragons adventure. The world is an infinite grid of tiles; moving the party onto an unexplored tile asks a remote LLM to narrate a new location, which is classified into one of 36 canonical terrain types and rendered on a tile map. Everything persists per campaign.

**Hard constraints (do not vary without redesign):**
- **Stack:** Python 3 standard library only for the backend (`http.server`, `json`, `urllib`, `re`, `random`, `datetime`, `os`, `sys`). The GUI is a **single self-contained HTML file** — no build step, no framework, no external assets or CDN dependencies.
- **AI:** One remote OpenAI-compatible chat host (default Ollama). The backend is the *only* component that talks to the AI; the browser never calls the LLM directly.
- **Server-authoritative state:** party position, scenes, and movement log live in the server's save file. The browser keeps only a display cache (localStorage) and must resync from `GET /api/status`.
- **Graceful degradation:** if the AI host is unreachable or times out, the game must remain fully playable via rule-based fallbacks.
- **Security:** all user/AI-supplied text is escaped before DOM insertion; inputs are sanitized of `<`/`>`; no `eval`; no secrets committed.
- **Portability:** project root resolved relative to `game_server.py` (`os.path.dirname(os.path.abspath(__file__))`) so the game runs from any working directory. No absolute home paths anywhere.

**Default configuration values:**

| Setting | Value |
|---------|-------|
| Server port (CLI arg) | `8100` |
| AI base URL | `http://192.168.0.105:11434/v1` (env override `DND_AI_URL`) |
| AI model | `qwen4:35b-a3b-q4_K_M` (env override `DND_AI_MODEL`) |
| Chat endpoint | `POST {aiUrl}/chat/completions` |
| Scene generation | temperature 0.9, max_tokens 300, 60s timeout |
| Action narration | temperature 0.7, max_tokens 250, 60s timeout |
| Max scenes per campaign | 30 |
| Movement log cap | last 50 entries |
| Default party | Kaelen (Fighter 25/40), Lyra (Rogue 17/30), Finnian (Wizard 11/25), Thalia (Cleric 21/40) |

---

## 2. Architecture

### 2.1 Components

```
Browser (interactive_html.html)                Server (game_server.py)
┌──────────────────────────────┐    JSON/HTTP   ┌──────────────────────────────┐
│ 3-column CSS grid layout    │ ─────────────► │ REST API (BaseHTTPRequest    │
│ - party sidebar (left)      │                 │ Handler, threaded off main   │
│ - map + scene (center)      │                 │ thread is optional)          │
│ - status sidebar (right)    │                 │                              │
│ modals: settings tabs,       │                 │ tile_registry.py             │
│   new campaign form          │                 │  - TERRAIN_TILES (36)        │
│ JS: fetch() to /api/*,      │                 │  - KEYWORD_MAP + classifier  │
│   localStorage cache         │                 │ chat_completion() → AI host  │
└──────────────────────────────┘                 │ state.json per campaign      │
                                                 └──────────────────────────────┘
```

Files to create:

| File | Purpose |
|------|---------|
| `game_server.py` | REST backend + static GUI serving |
| `interactive_html.html` | Self-contained GUI (HTML + CSS + JS inline) |
| `tile_registry.py` | 36 terrain tiles, keyword classifier, underground detection |
| `config/ai/base_settings.json` | Shared AI config reference |
| `games/active_campaign.txt` | One line: slug of the active campaign |
| `games/<slug>/save_state/state.json` | Per-campaign persistent state |
| `docs/`, `README.md`, `.gitignore` | Documentation |

### 2.2 Data flow: movement (the core loop)

1. User clicks a D-pad button or presses an arrow key → `moveDirection(dir)`.
2. GUI shows the Loading spinner, `POST /api/move {"direction": dir}`.
3. Server computes target cell `(x+dx, y+dy)` from state's `party_position`; directions map: north=(0,-1), south=(0,1), east=(1,0), west=(-1,0).
4. If a scene already exists at that cell → reuse it. If not and scene count < 30 → `generate_scene()`:
   - Build prompt (see §4.1); call the AI chat endpoint.
   - Parse the response's leading `TERRAIN: <key>` marker against the terrain registry; fall back to keyword classification of the full text; final fallback `plains`.
   - Assemble scene object (see §3.1), append to state, save.
5. Server updates `party_position`, `current_scene`, appends to `movement_log` (capped 50), saves state, returns `{success, direction, from, to, created, scene, party_position}`.
6. GUI hides spinner, updates party position, appends to discovery log, re-renders map, shows the current scene.

### 2.3 Data flow: action narration

GUI action chip or textarea → `POST /api/action {prompt, scene_context}` → server calls AI with DM narration prompt (§4.2) → returns `{action, prompt, result, ai_used, timestamp}`; on failure returns a canned fallback result keyed by action type.

### 2.4 Invariants

- Every scene has exactly one terrain key from the registry; underground scenes (`cave`, `crystal_cave`, `dungeon`, `mine`) render only on the underground layer.
- Grid cells are unique per campaign; the GUI renderer also dedupes via a Map keyed `"x,y"`.
- Clicking a tile never moves the party — viewing is read-only.
- The active campaign is always exactly one slug in `games/active_campaign.txt`; deleting the active campaign removes the pointer and resets the GUI.
- New campaigns always display at least a 3×3 grid centered on origin (the renderer clamps bounds to ±1).

---

## 3. Data Specifications

### 3.1 Scene object

```json
{
  "id": 1735100000.123,
  "icon": "🌲",
  "terrain": "forest",
  "underground": false,
  "name": "Misty Pine Hollow",
  "description": "TERRAIN: forest\n<2-3 sentence AI narration>",
  "coordinates": [42.13, 77.9],
  "grid": [3, -1],
  "ai_used": true
}
```

- `grid` is `[x, y]`; only present for scenes created via movement.
- `underground` is derived: `terrain in {cave, crystal_cave, dungeon, mine}`.
- `id` may be a float timestamp; GUI treats scenes as append-only keyed by grid cell.

### 3.2 Campaign state (`games/<slug>/save_state/state.json`)

```json
{
  "campaign": "Party Name",
  "created": "ISO timestamp",
  "scenes": [ /* scene objects */ ],
  "current_scene": 1735100000.123,
  "party": [ {"name": "...", "class": "...", "hp": 25, "max_hp": 40,
              "stats": {"STR":16,"DEX":12,"CON":14,"INT":10,"WIS":10,"CHA":12},
              "race": "Human", "inventory": ["Longsword", "..."]} ],
  "actions_taken": [],
  "party_position": [0, 0],
  "movement_log": [{"from":[0,0],"to":[1,0],"direction":"east"}],
  "aiUrl": "http://host:11434/v1",
  "aiModel": "model-name",
  "settings": {"campaign_name":"...","setting":"...","tone":"...","difficulty":"...",
               "alignment":"...","rules":"5e","notes":"..."}
}
```

Party member normalization (applied on every state load and campaign creation): fill `stats` from a per-name default table when absent, fill `race`/`inventory` defaults, default `hp`/`max_hp` to 10.

### 3.3 Terrain registry (`tile_registry.py`)

A dict of exactly 36 canonical terrain keys → `{icon, label}`:

`plains, forest, dark_forest, mountains, hills, desert, swamp, coast, ocean, river, lake, tundra, jungle, cave, volcano, ruins, castle, city, village, town, dungeon, temple, tower, bridge, keep, mine, port, farm, graveyard, inn, market, campsite, oasis, glacier, badlands, crystal_cave`

Plus:
- `KEYWORD_MAP`: ordered list of `(keyword, terrain)` pairs, first match wins (e.g. `('dark forest','dark_forest')` before `('forest','forest')`).
- `classify_terrain(text)`: lowercase scan of KEYWORD_MAP; default `plains`.
- `UNDERGROUND_TERRAINS = {cave, crystal_cave, dungeon, mine}` + `is_underground_terrain()`.
- `tile_for_terrain(terrain)`: returns `{terrain, icon, label}`, defaulting to plains.

The GUI mirrors the same 36 terrains for icon lookup and underground filtering.

---

## 4. AI Prompt Specifications

### 4.1 Scene generation prompt

```
You are a Dungeon Master for a fantasy D&D campaign. Describe a new location in
2-3 vivid sentences. Theme/prompt: {prompt}. Begin your reply with a line
formatted exactly as `TERRAIN: <terrain>` where <terrain> is ONE of these
terrain types: {comma-separated list of all 36 registry keys}. Then write the
description as plain prose. No JSON.
```

Parsing rule (`extract_terrain`): regex `^\s*TERRAIN\s*:\s*([A-Za-z _-]+)` on the response; normalize to lowercase snake_case; accept only if the key exists in the registry; otherwise keyword-classify the response text; otherwise `plains`.

### 4.2 Action narration prompt

```
You are the Dungeon Master narrating a D&D session. Current scene:
{scene_context}. The player says/does: {text}. Narrate the outcome in
2-3 vivid sentences.
```

Fallback results when the AI fails: canned strings for `explore`, `rest`, `trade`, `fight`; generic echo otherwise. `ai_used` flags whether the response came from the LLM.

---

## 5. API Specification

All responses JSON, CORS enabled (`Access-Control-Allow-Origin: *`), `Content-Type: application/json`. Writes tolerate client disconnects (catch BrokenPipeError).

| Endpoint | Method | Request body | Response | Notes |
|----------|--------|--------------|----------|-------|
| `/` | GET | — | HTML | Serve `interactive_html.html` |
| `/api/scenes` | GET | — | `{scenes: [...]}` | Active campaign's scenes |
| `/api/status` | GET | — | `{status, total_scenes, ai_connected, ai_url, ai_model, party_position, campaign, party: [...]}` | Party includes normalized stats/race/inventory; probes AI host `/api/tags` (strip `/v1`) or `/v1/models` |
| `/api/tiles` | GET | — | `{tiles: {key: {icon,label}}}` | Full registry |
| `/api/campaigns` | GET | — | `{campaigns: [{id, party_name, scenes, party_size, created}], active}` | Registry = contents of `games/` |
| `/api/generate` | POST | `{prompt}` | scene object | Direct AI scene generation |
| `/api/action` | POST | `{prompt?, action?, scene_context?}` | `{action, prompt, result, ai_used, timestamp}` | AI narration with fallback |
| `/api/move` | POST | `{direction}` | `{success, direction, from, to, created, scene, party_position}` or `{error}` | Server-authoritative; creates scene when cell empty and count < 30 |
| `/api/config` | POST | `{aiUrl?, aiModel?}` | `{success, ...}` | Persists AI settings into state |
| `/api/save` | POST | partial state | `{success, ...}` | Client-driven persistence |
| `/api/campaign/new` | POST | full form payload (§6.3) | `{success, campaign, party_name, party_size}` | Slugify, write state, activate |
| `/api/campaign/switch` | POST | `{campaign}` | `{success}` or 404 | Activate existing |
| `/api/campaign/delete` | POST | `{campaign?}` | `{success, campaign, removed, deleted_active}` | Defaults to active; clears pointer when active deleted |

Slug rules: `slugify_campaign` lowercases and replaces spaces with underscores; campaign names validated against `^[A-Za-z0-9_-]{1,64}$`.

---

## 6. GUI Specification

### 6.1 Layout

- `.container` max-width 1120px; `.game-layout` CSS grid `220px 1fr 240px` (collapses to one column ≤900px).
- **Left sidebar — 👥 Party:** one card per character showing name (class), race/level line, HP bar (width = hp/max_hp %), six ability-score badges (STR/DEX/CON/INT/WIS/CHA), 🎒 inventory line. Rendered from `/api/status` party data; static fallback markup mirrors the default party.
- **Center column:** World Map panel (above) then Scene Description panel (below):
  - Map: layer-toggle button (⛏️) above the grid; tile grid rendered by `renderGrid` (blue discovered, orange current with ❓, blank cells between bounds); minimum 3×3 centered on origin; D-pad (grid areas `. n . / w c e / . s .`) to the right of the grid; "Loading... " spinner (CSS keyframe ring) below the D-pad, shown during `/api/move`.
  - Scene panel: current description (`#scene-display`), viewed-tile box (click-to-view, read-only), ⚔️ action-chip row, interaction textarea (Enter sends, Shift+Enter newline), AI response box.
- **Right sidebar — 📊 Status:** server badge, AI host badge (green/red), Save/Load buttons, discovery log (prepend entries).
- **⚙️ Settings button:** fixed top-right; opens a compact tabbed modal.

### 6.2 Settings modal (3 sub-menu tabs)

Tab bar: 🔗 AI | 🎮 GUI | 🎲 Campaigns.
- **AI:** server URL, auth token, response format, model, test-connection result, Save/Test buttons.
- **GUI:** game server URL, auto-connect select, AI status indicator toggle, Save.
- **Campaigns:** campaign overview list, 🆕 Start New Campaign button, 📂 Load Campaign menu (per-campaign Load → `/api/campaign/switch` + reload), 🗑️ Delete Campaign menu (per-campaign, **two-step inline confirm** — click once to arm, again within 5s to delete; no native `confirm()`).

Campaign menus must refresh whenever the modal opens. (Pitfall: wire the trigger button through the modal's `open` method, not a captured pre-wrap reference.)

### 6.3 New Campaign form

Fields: Party Name* (save-file name), Setting/World, Tone (heroic/grimdark/lighthearted/mystery/intrigue), Difficulty (easy/standard/hard/deadly), Ruleset, Alignment, Notes, plus a dynamic party builder (per row: name, class from D&D class list, level, HP, race from D&D race list; add/remove rows). Submit → `POST /api/campaign/new`; on success clear local caches and reload.

### 6.4 Interaction rules

- Arrow keys move the party unless focus is in a textarea/input.
- Tile click = view only (never moves the party).
- Layer toggle filters scenes: underground layer shows only the 4 underground terrains.
- Action chips (9): Explore, Look Around, Listen, Fight, Rest, Trade, Cast a Spell, Talk, Perception Check — clicking fills the interaction box with the mapped prompt and sends it.
- All server/AI text passes through an escape helper before `innerHTML`; inputs strip `<`/`>`.
- Auto-sync party position from `/api/status`; localStorage keys `dnd_scenes`, `dnd_party_position` are cache only.

---

## 7. Non-Functional Requirements

- **Performance:** scene generation is the slow path (30–90s for large local models); UI must never block — spinner + async fetch. Action narration similar but shorter.
- **Robustness:** every AI call wrapped in try/except with timeout; fallbacks keep the game playable; malformed save files should surface as errors, not crashes.
- **Testing hooks:** all game logic reachable via HTTP so it can be driven by `curl` or headless-browser tests (Playwright/Chromium).
- **Docs:** README as consolidated entry point; `docs/` holds API reference, guides, and templates; keep docs updated with any behavior change.

---

## 8. Acceptance Criteria (verify a rebuild against these)

**Backend**
- [ ] `python3 game_server.py 8100` starts with no third-party dependencies; GUI served at `/`.
- [ ] `GET /api/status` returns party with hp/max_hp, stats (6 scores), race, inventory; `ai_connected` reflects a live probe.
- [ ] `GET /api/tiles` returns exactly 36 terrains.
- [ ] `POST /api/move` moves one tile; first entry into an empty cell creates an AI scene with a registry terrain; revisiting is instant; 31st scene is rejected with an error.
- [ ] `POST /api/action` returns AI narration when reachable (`ai_used: true`) and a fallback otherwise.
- [ ] Campaign endpoints create/switch/delete correctly; deleting the active campaign resets the pointer.

**GUI**
- [ ] Three-column layout; party cards show HP, stats, race, inventory.
- [ ] Map shows 3×3+ grid; current tile orange, discovered blue; tile click views without moving; arrow keys + D-pad move.
- [ ] Loading spinner appears during move-to-unexplored and disappears on completion.
- [ ] Underground layer toggle shows only cave/crystal_cave/dungeon/mine scenes.
- [ ] Settings modal has 3 working tabs; campaign Load/Delete menus populate; delete uses two-step confirm.
- [ ] New campaign form creates a save file named after the party and reloads into it.

**AI integration**
- [ ] Scene responses begin with `TERRAIN: <key>`; unknown/missing markers fall back to keyword classification; every stored scene terrain is a registry key.
- [ ] Killing the AI host leaves the game playable (fallback scenes/actions).

**Docs**
- [ ] README quick start works verbatim; API table matches implemented endpoints.