# New Campaign Creation Template

## Step 1: Create Directory Structure
```bash
mkdir -p games/[campaign_name]/save_state
mkdir -p games/[campaign_name]/logs
```

Replace `[campaign_name]` with the unique campaign name (no spaces or special characters).

---

## Step 2: Create Campaign Configuration File

**Location:** `config/ai/[campaign_number].json`

**Template:**
```json
{
  "campaign_id": [NEXT_ID],
  "campaign_name": "[Campaign Name]",
  "path": "games/[campaign_name]",
  "ai_config": {
    "model": "[model_identifier]",
    "personality": "[personality_type]",
    "settings_file": "config/ai/base_settings.json"
  },
  "session_tracking": {
    "save_directory": "games/[campaign_name]/save_state/",
    "log_directory": "games/[campaign_name]/logs/"
  }
}
```

**AI Guidelines:**
- `[NEXT_ID]`: Get the next available ID from config/main.json
- `[model_identifier]`: Use existing model (e.g., "llm_v1") or specify new one
- `[personality_type]`: Choose from: adventure_master, dungeon_master, roleplay_specialist
- Update `config/main.json` after creating this file

---

## Step 3: Create Campaign README

**Location:** `games/[campaign_name]/README.md`

**Template:**
```markdown
# [Campaign Name] - AI D&D Game

## Description
[Describe the campaign premise, setting, and theme here]

## Characters
- [Character Name] - [Class/Race/Background]
- [Character Name] - [Class/Race/Background]

## Current Session
- Status: ⏸️ Paused / 🟢 Active / ⏹️ Completed
- Last played: [YYYY-MM-DD]

## Adventure Log
See `docs/ADVENTURE_LOG.md` for logging format.
```

---

## Step 4: Update Main Configuration

**Location:** `config/main.json`

**AI Guidelines:**
1. Add new game entry to the "games" array
2. Assign next available ID (increment from highest existing ID)
3. Set path correctly: `games/[campaign_name]`
4. Reference appropriate AI config file from config/ai/ directory
5. Initialize empty game_state object

---

## Step 5: Update Adventure Log Template

**Location:** `docs/ADVENTURE_LOG.md`

**Template for new campaign entries:**
```markdown
# Adventure Log - [Campaign Name]

## Session [YYYY-MM-DD] - Title: "[Session Title]"
- **Scene:** [Description of the scene]
- **Player Actions:** What players did
- **AI Responses:** Narration, table rolls, outcomes  
- **Results:** Advancement, loot, plot development

---
```

**AI Guidelines:**
- Add campaign name at top as section header
- Create new session entries with dates and titles

---

## Step 6: Copy Base AI Settings (Optional)

If this campaign needs custom AI settings:

1. Copy `config/ai/base_settings.json`
2. Rename to: `config/ai/[campaign_name].json`
3. Customize the model, personality, or system_commands as needed
4. Update main.json to reference the new settings file

---

## Final Checklist

- [ ] Directory structure created
- [ ] Campaign config file created in `config/ai/`
- [ ] README.md created with campaign description
- [ ] `config/main.json` updated with new game entry
- [ ] Adventure log template updated (optional)
- [ ] Custom AI settings copied if needed

---

## Next Steps for Human User

After AI creates the structure:
1. Review all created files
2. Edit README.md to fill in campaign details
3. Customize AI personality/settings as desired
4. Update adventure log with initial setup notes
