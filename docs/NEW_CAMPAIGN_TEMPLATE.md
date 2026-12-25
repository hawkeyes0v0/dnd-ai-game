# New Campaign Creation Template

This template covers creating a new campaign for the AI D&D game. **Preferred method:** the running game server's API (or the GUI's 🆕 Start New Campaign form), which handles all file creation, naming, and activation automatically. Manual steps are provided for offline/bulk creation.

---

## Method 1: API (Recommended)

Start the server, then create the campaign in one request:

```bash
python3 game_server.py 8100 &
curl -X POST http://localhost:8100/api/campaign/new \
  -H 'Content-Type: application/json' \
  -d '{
    "party_name": "The Dragon Slayers",
    "setting": "Forgotten Realms",
    "tone": "heroic",
    "difficulty": "standard",
    "rules": "5e",
    "alignment": "good",
    "notes": "Homebrew campaign",
    "characters": [
      {"name": "Kaelen", "class": "Fighter", "level": 1, "max_hp": 12, "race": "Human"}
    ]
  }'
```

The server:
- Slugifies the party name (spaces → underscores, e.g. `the_dragon_slayers`)
- Writes `games/<slug>/save_state/state.json` with the full default state shape (scenes, party, position, movement log, AI settings)
- Normalizes party members (adds default stats/race/inventory when applicable)
- Sets `games/active_campaign.txt` to the new campaign

Verify with `curl http://localhost:8100/api/campaigns`.

GUI equivalent: ⚙️ Settings → 🎲 Campaigns tab → 🆕 Start New Campaign → fill the form → ✅ Create Campaign.

---

## Method 2: Manual (Offline / Bulk)

### Step 1: Create Directory Structure
```bash
mkdir -p games/[campaign_name]/save_state
mkdir -p games/[campaign_name]/logs
```

`[campaign_name]` becomes the save-file name. Use `[A-Za-z0-9_-]` characters only (the server enforces `^[A-Za-z0-9_-]{1,64}$`).

### Step 2: Write the State File

**Location:** `games/[campaign_name]/save_state/state.json`

```json
{
  "campaign": "[Campaign Name]",
  "created": "[YYYY-MM-DDTHH:MM:SS]",
  "scenes": [],
  "current_scene": null,
  "party": [
    {"name": "[Name]", "class": "[Class]", "hp": 10, "max_hp": 10}
  ],
  "actions_taken": [],
  "party_position": [0, 0],
  "movement_log": [],
  "aiUrl": "http://192.168.0.105:11434/v1",
  "aiModel": "qwen4:35b-a3b-q4_K_M",
  "settings": {
    "campaign_name": "[Campaign Name]",
    "setting": "[World/setting]",
    "tone": "[heroic|grimdark|lighthearted|mystery|intrigue]",
    "difficulty": "[easy|standard|hard|deadly]",
    "alignment": "[alignment]",
    "rules": "5e",
    "notes": "[freeform]"
  }
}
```

The server auto-fills missing party stats/race/inventory on load for the four classic characters; custom characters keep whatever fields you provide.

### Step 3: Activate the Campaign

```bash
echo "[campaign_name]" > games/active_campaign.txt
```

### Step 4 (Optional): Campaign README

**Location:** `games/[campaign_name]/README.md`

```markdown
# [Campaign Name] - AI D&D Game

## Description
[Campaign premise, setting, theme, and tone]

## Characters
- [Name] - [Class/Race/Background]

## Current Session
- Status: ⏸️ Paused / 🟢 Active / ⏹️ Completed
- Last played: [YYYY-MM-DD]

## Adventure Log
See `../../docs/ADVENTURE_LOG.md` for the logging format.
```

### Step 5 (Optional): Adventure Log Entry

Add a section to `docs/ADVENTURE_LOG.md`:

```markdown
# Adventure Log - [Campaign Name]

## Session [YYYY-MM-DD] - Title: "[Session Title]"
- **Scene:** [Description of the scene]
- **Player Actions:** What players did
- **AI Responses:** Narration, table rolls, outcomes
- **Results:** Advancement, loot, plot development
```

---

## Final Checklist

- [ ] `games/<name>/save_state/state.json` written and valid JSON (`python3 -m json.tool`)
- [ ] Campaign appears in `GET /api/campaigns`
- [ ] `games/active_campaign.txt` points to it (or use the GUI 📂 Load menu)
- [ ] Campaign README drafted (optional)
- [ ] Adventure log section added (optional)

## Managing Campaigns After Creation

| Action | API | GUI |
|--------|-----|-----|
| List | `GET /api/campaigns` | ⚙️ → 🎲 Campaigns tab |
| Switch active | `POST /api/campaign/switch` `{"campaign":"<name>"}` | 📂 Load Campaign → Load |
| Delete all save data | `POST /api/campaign/delete` `{"campaign":"<name>"}` | 🗑️ Delete Campaign → Delete twice |

To build this entire game from scratch, see [GAME_DESIGN_TEMPLATE.md](./GAME_DESIGN_TEMPLATE.md).