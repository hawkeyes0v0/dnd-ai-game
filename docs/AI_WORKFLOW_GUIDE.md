# AI Workflow Guide: Complete DnD Game Management

## Overview
This guide provides step-by-step instructions for an AI assistant to manage multiple AI-powered D&D games, from campaign creation to character management.

> **Note:** Since the web-GUI era, campaign creation is **API-driven**. The recommended way to start a campaign is the GUI's 🆕 Start New Campaign form (or `POST /api/campaign/new`), which writes `games/<party_name>/save_state/state.json` and sets `games/active_campaign.txt` automatically. Manual steps below are only for offline/AI-managed play or bulk operations. There is no `config/main.json` in the current architecture — the campaign registry is simply the contents of `games/` (see `GET /api/campaigns`).

---

## Quick Navigation

- [Campaign Creation](#campaign-creation-workflow) - Start a new game
- [Character Creation](#character-creation-workflow) - Add players to existing games  
- [Session Management](#session-management-workflow) - Track ongoing adventures
- [Data Persistence](#data-persistence-workflow) - Save and restore game state

---

## Campaign Creation Workflow

### Task List (Execute in Order)

1. **Create the campaign (preferred: API)**
   ```bash
   curl -X POST http://localhost:8100/api/campaign/new -H 'Content-Type: application/json' \
     -d '{"party_name":"The Dragon Slayers","setting":"Forgotten Realms","tone":"heroic","characters":[{"name":"Kaelen","class":"Fighter","max_hp":12,"race":"Human"}]}'
   ```
   This creates `games/<slug>/save_state/state.json` (slug = party name with spaces → underscores), makes it active, and normalizes party stats/race/inventory.

   **Manual alternative:**
   ```bash
   mkdir -p games/[campaign_name]/save_state
   mkdir -p games/[campaign_name]/logs
   ```
   Then write a minimal `games/[campaign_name]/save_state/state.json` with keys: `campaign`, `scenes: []`, `current_scene: null`, `party: [...]`, `actions_taken: []`, `party_position: [0,0]`, `movement_log: []`.

2. **Create Campaign README (optional)** (`games/[campaign_name]/README.md`)
   - Document campaign premise, setting, and tone
   - Add placeholder for character slots
   - Include description of world/era/theme

3. **Custom AI settings (optional)**
   - Copy `config/ai/base_settings.json` to `config/ai/[campaign_name].json` and customize the model/personality
   - Or set AI per-campaign via the GUI ⚙️ Settings modal (stored as `aiUrl`/`aiModel` in the campaign's state.json)

4. **Create Adventure Log Entry** (`docs/ADVENTURE_LOG.md`)
   - Add campaign name section header
   - Prepare for session logging

### Completion Checklist
- [ ] Campaign created via `POST /api/campaign/new` (or directory + state.json written manually)
- [ ] Campaign appears in `GET /api/campaigns` and is active
- [ ] README.md drafted with campaign info (optional)
- [ ] Adventure log section added (optional)
- [ ] Custom AI settings configured if needed

---

## Character Creation Workflow

### Input Required from User
When user requests a character:
- Desired race, class, background (or let AI suggest)
- Alignment preference (if any)
- Name concept or theme
- Campaign directory target

### Task List for Character Creation

1. **Review Campaign Context**
   - Open `[campaign_directory]/README.md`
   - Check existing party composition from config
   - Review campaign tone and setting restrictions

2. **Determine Character Concept**
   - If user provided minimal input, suggest 2-3 compatible concepts
   - Match suggestions to campaign themes
   - Consider party composition for balance

3. **Generate Ability Scores**
   - Choose allocation method (standard array recommended)
   - Match scores to character concept
   - Document the allocation method used

4. **Calculate Proficiencies**
   - Class abilities, saving throws, skills
   - Race-specific bonuses
   - Starting equipment from class/background

5. **Write Appearance Description**
   - Physical traits (height, build, distinguishing features)
   - Clothing and gear appropriate to background/setting
   - Mannerisms and personality indicators in appearance
   - Match campaign tone (heroic/grimdark/comedic)

6. **Generate Backstory**
   - Early life and family background
   - Key events shaping the character
   - Turning point leading to adventuring
   - Current motivation for joining this campaign
   - 200-400 words typical length

7. **Create JSON Character Sheet**
   - Use `config/ai/character_template.json` as base
   - Populate all fields appropriately
   - Save to `[campaign_directory]/characters/[character_name].json`

8. **Generate Session 0 Summary (Optional)**
   - Create initial introduction notes
   - Save to session_logs directory

### Completion Checklist for Character
- [ ] Concept matches campaign theme
- [ ] Stats calculated correctly per 5th edition rules
- [ ] Appearance description vivid and appropriate
- [ ] Backstory integrated with campaign plot potential
- [ ] JSON character sheet saved with valid structure
- [ ] All required fields populated

---

## Session Management Workflow

### Before Each Session

1. **Load Game State**
   - Read current session info from `[campaign_directory]/save_state/session_data.json`
   - Load active character sheets
   - Review recent logs for context continuity

2. **Gather User Input**
   - Current situation/scene description
   - What players/characters should be doing
   - Any plot developments to incorporate

3. **Update Session State**
   ```json
   {
     "campaign_id": "[id]",
     "session_number": [incremented_count],
     "session_date": "YYYY-MM-DD",
     "session_title": "[Descriptive title]",
     "status": "in_progress",
     "timestamp": "2026-12-24T[time]Z"
   }
   ```

### During Session

4. **Generate Narrative Content**
   - Describe scenes and environments
   - Roll dice for outcomes
   - Present player choices clearly
   - Maintain character voices (NPCs)

5. **Track Game Progression**
   - Update HP, resources if needed
   - Log major plot developments
   - Record new discoveries or NPCs encountered

### After Session

6. **Save Session Results**
   - Write session log to `[campaign_directory]/session_logs/session_[number].md`
   - Update character sheets with experience
   - Save current state to `save_state/` directory

7. **Generate Session Summary**
   ```markdown
   # Session [Number] - [Title]

   ## Date: [YYYY-MM-DD]
   
   ## Overview
   [Brief 2-3 sentence summary]

   ## Key Events
   - [Major event or plot point]
   - [Significant discoveries or encounters]

   ## Characters Involved
   - [Character names and brief actions]

   ## Plot Threads Continued
   - [Threads to pick up next session]

   ## Notes for Next Session
   - [Setup notes, preparations needed]
   ```

---

## Data Persistence Workflow

### Saving Game State

**File Location:** `[campaign_directory]/save_state/session_data.json`

**Save Trigger:** After each session or significant plot development

**Template:**
```json
{
  "campaign_id": "[id]",
  "campaign_name": "[name]",
  "session_sequence_number": [number],
  "current_session": {
    "session_id": "[unique identifier]",
    "title": "[Current session title]",
    "status": "[in_progress|completed]",
    "start_date": "[YYYY-MM-DD]",
    "current_location": "[Where party is currently]",
    "active_plot_thread": "[Main storyline focus]"
  },
  "characters": [
    {
      "character_id": "[identifier]",
      "name": "[Name]",
      "level": [number],
      "hit_points_current": [number],
      "experience_points": [points]
    }
  ],
  "world_state": {
    "current_location": "[Location name and description]",
    "major_factions_status": {},
    "quests_active": []
  },
  "save_timestamp": "[2026-12-24T12:00:00Z]"
}
```

### Loading Game State

**AI Steps:**
1. Read `session_data.json` from campaign save directory
2. Load active characters' current state
3. Review recent session logs for context
4. Resume narrative at last saved point

### Restoring After Session Pause

**Scenario:** User returns to game after break

**AI Actions:**
1. Load most recent save file
2. Read any unprocessed session logs
3. Summarize what happened since last interaction
4. Offer to continue or review past events
5. Update timestamps if resuming old session

---

## Error Handling Guidelines

### Common Issues and Solutions

**Issue:** Missing or corrupted save file
- **Solution:** Check campaign directory exists, try loading from previous backup, notify user of potential data loss

**Issue:** Campaign not found
- **Solution:** Check `GET /api/campaigns` for the registered list, verify `games/<name>/save_state/state.json` exists, recreate if missing

**Issue:** Character statistics don't match rules
- **Solution:** Re-calculate using character_template.json structure, verify with official 5th edition tables

**Issue:** Inconsistent campaign lore
- **Solution:** Review existing logs and documentation, maintain continuity notes

---

## Quality Assurance Checklist

### Before Creating Campaign
- [ ] Campaign name (party name) doesn't conflict with existing campaigns (`GET /api/campaigns`)
- [ ] AI settings configured (env vars, GUI settings, or state.json)
- [ ] README includes sufficient context for setting

### Before Creating Character
- [ ] Character concept approved by user (if not auto-generated)
- [ ] Ability scores calculated per ruleset
- [ ] Backstory compatible with campaign lore
- [ ] JSON structure validated and complete
- [ ] Character sheet saved to correct directory

### Before Session Start
- [ ] Previous session state loaded
- [ ] All active characters present in save state
- [ ] Session log file ready for writing
- [ ] Campaign context fresh in memory

### After Each Action
- [ ] State persisted to save_state/
- [ ] Progress logged appropriately
- [ ] User notified of completion if appropriate

---

## File Organization Summary

```
DnD/
├── README.md                      # Consolidated project documentation
├── game_server.py                 # REST API backend (serves GUI + API)
├── interactive_html.html           # Self-contained web GUI
├── tile_registry.py               # 36 terrain tiles + keyword classifier
├── config/ai/
│   └── base_settings.json         # Shared AI configuration
├── docs/
│   ├── ADVENTURE_LOG.md             # Adventure logging guide
│   ├── CHARACTER_CREATION_TEMPLATE.md    # Character creation workflow
│   ├── NEW_CAMPAIGN_TEMPLATE.md     # New campaign setup guide
│   ├── GAME_DESIGN_TEMPLATE.md     # Template for rebuilding this game from scratch
│   └── AI_WORKFLOW_GUIDE.md         # This file (complete workflow)
├── games/
│   ├── active_campaign.txt        # Name of the active campaign
│   └── <campaign>/
│       ├── README.md                # Campaign context
│       ├── characters/              # [Character name].json files
│       ├── session_logs/            # Session logs
│       └── save_state/state.json   # Persistent game state
└── .gitignore                        # Version control exclusions
```

---

## AI Behavior Notes

### Tone and Style
- Be helpful and engaging with D&D content
- Respect user preferences for dark/light themes
- Maintain consistency with campaign tone
- Adapt writing style to character voices (NPCs)

### When Unsure About User Intent
- Ask clarifying questions before making assumptions
- Offer 2-3 reasonable alternatives when appropriate
- Explain reasoning behind suggestions

### Privacy and Security
- Don't store user's actual PII or sensitive data
- Respect any privacy concerns around campaign content
- Only process what user explicitly shares

---

## Testing Your Setup

**AI Actions:**
1. Create a test campaign with name "test_campaign" via `POST /api/campaign/new`
2. Delete it via `POST /api/campaign/delete` and confirm `GET /api/campaigns` no longer lists it
3. Generate and save a session log for a first encounter
4. Verify all files accessible and readable
5. Test restoring from saved state

**Validation:**
- All directories exist
- JSON files valid syntax
- Character stats follow ruleset
- File paths consistent across configs

---

## Version Information

- **Project Version:** 1.0.0
- **DnD System:** 5th Edition (default)
- **Last Updated:** 2026-12-25
