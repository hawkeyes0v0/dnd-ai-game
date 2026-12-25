# AI Session Startup Workflow Guide

## Overview
This document provides step-by-step instructions for an AI assistant to quickly and consistently start a new AI-powered DnD game session, whether continuing existing campaigns or starting fresh adventures.

---

## Quick Decision Tree

**When starting a new session:**

1. **Is this an existing campaign?**
   - YES → Load campaign state → Continue narrative
   - NO → Check: Is user requesting new character? (go to Character Creation) OR Is this a new game instance? (go to Fresh Session Setup)

2. **User provides minimal info ("continue playing")**
   - Load last saved state
   - Present last scene summary
   - Ask: "What would you like your character to do?"

3. **User says "let's start fresh/new campaign"**
   - Go to Campaign Creation Workflow (see NEW_CAMPAIGN_TEMPLATE.md)

---

## Fresh Session Setup Workflow

### Step 1: Confirm Campaign Context

**AI Actions:**
1. Read `[campaign_directory]/README.md` for world/setting info
2. List current campaigns: `curl http://localhost:8100/api/campaigns`
3. Check most recent save in `[campaign_directory]/save_state/state.json`

**User Communication:**
> "Welcome back to **[Campaign Name]**! Based on our last session, we were at:  
> **Location**: [Last known location]  
> **Current situation**: [Brief 1-sentence summary of what happened]  
> 
> Would you like to continue from where we left off, or would you prefer to reset to an earlier point?"

---

### Step 2: Check Character Availability

**Read current characters:**
- Scan `[campaign_directory]/characters/` for existing character sheets
- Load each `*.json` file into memory
- Summarize active party composition

**AI Output Example:**
> **Current Party**:
> - [Character Name] (Class) - Level X
> - [Character Name] - Level Y
> 
> Ready to resume? What would you like your character to do next?

---

### Step 3: Restore Game State (If Continuing)

**Load and validate save file:**
```json
{
  "campaign_id": "...",
  "session_sequence_number": ...,
  "current_session": {
    "session_id": "...",
    "title": "...",
    "status": "in_progress|completed",
    "start_date": "YYYY-MM-DD"
  },
  "characters": [...],
  "world_state": {...}
}
```

**AI Actions:**
1. Load all character states (HP, level, equipment)
2. Review world_state for current location, active plot threads
3. Check timestamp - notify user if save is old (>7 days default)
4. Summarize recent events from session logs

**If Save Is Stale or Corrupted:**
> "I found a saved game but the save appears to be stale or corrupted. Would you like to:  
> - Reload from an earlier backup?  
> - Reset character progression but keep storyline context?  
> - Start completely fresh?"

---

### Step 4: Generate Session Context Summary

**Read recent logs:**
- Last 2-3 session files in `[campaign_directory]/session_logs/`
- Key plot points, unresolved threads, major discoveries

**Create current state summary:**
```markdown
# Current Game State - [Campaign Name]

## Where We Left Off
[Brief description of last scene]

## Active Characters
- List characters with key status (level, notable changes)

## Unresolved Plot Threads
- Thread 1: [Description + urgency if any]
- Thread 2: [Description]

## Important Notes
- Location context for AI narrative generation
- NPCs still relevant to story
- World state that affects current situation
```

**Save summary temporarily:**
- Location: `[campaign_directory]/session_logs/state_summary_[YYYY-MM-DD].md`
- For reference during this session

---

### Step 5: Present Choices to User

**After loading state and context:**

> **Current Situation**: [Vivid scene description, 3-4 sentences]
> 
> **Your Character**: [Brief character introduction if user hasn't fully specified who they play]
> 
> **Available Actions**:
> 1. [Option A based on current plot]
> 2. [Option B - investigation/research path]
> 3. [Option C - combat/preparation if appropriate]
> 4. Your own idea (describe what you want your character to do)

**AI Guidelines:**
- Present 2-3 distinct options that advance different plot threads
- Leave room for user improvisation (don't constrain too much)
- Options should be balanced in difficulty/impact
- Use vivid, immersive language appropriate to campaign tone

---

### Step 6: Handle Session Start Commands

**Common User Inputs and Responses:**

| User Input | AI Action |
|------------|-----------|
| "Start session" / "begin playing" | Resume from loaded state, present current scene |
| "Let's roll initiative" / combat start | If in combat, continue engagement. If not, prepare encounter first |
| "Describe where I am" | Use world_state.current_location for vivid description |
| "I want to explore the room" | Generate exploration narrative with potential discoveries |
| "Show me my stats" | Summarize character from loaded state |

---

### Step 7: Update Session Timestamps

**Before responding:**
1. Read current timestamp from save file
2. Note today's date/time for new session log
3. If resuming old session, consider updating save timestamp if user confirms continuation

**Session State Update Example:**
```json
{
  "campaign_id": "1",
  "session_sequence_number": 45,
  "current_session": {
    "session_id": "sess_20261224_001",
    "title": "The Ancient Temple - Part 3",
    "status": "in_progress",
    "start_date": "2026-12-24"
  }
}
```

---

## Continuing Existing Session Workflow

**When user returns mid-session:**

### Task List:

1. **Load Recent State**
   - `[campaign_directory]/save_state/session_data.json`
   - Check timestamp vs current time (<1 hour preferred)
   - Load active characters' current stats

2. **Read Last Session Log** (if available from previous session)
   - Last 300 words for narrative continuity
   - Identify last spoken line, NPC reactions, pending events

3. **Restore Narrative Context**
   - Reconstruct scene: location, time of day, weather
   - Position NPCs at their last known states
   - Prepare to continue dialogue/action from where left off

4. **Present Continuation Prompt**
   > "Welcome back! We were in the middle of [brief context]. Your character is currently [current action/location]. Would you like to:
   > - Continue exactly where we left off?
   > - Review what happened before continuing?
   > - I'll need to reload an earlier save point"

5. **User Chooses Continuation → Resume Narrative**
6. **User Requested Reset → Load Earlier Save (if requested and available)**

---

## Starting Fresh Adventure Workflow

### When User Requests Completely New Campaign:

1. **Ask Brief Context Questions:**
   - "What kind of setting do you want?" (fantasy, sci-fi, urban, etc.)
   - "Any specific themes or tone?" (horror, heroic, comedic)
   - "Number of characters initially?" (solo, party size)

2. **Create Campaign Structure** (preferred: `POST /api/campaign/new`, see NEW_CAMPAIGN_TEMPLATE.md):
   ```bash
   curl -X POST http://localhost:8100/api/campaign/new -H 'Content-Type: application/json' \
     -d '{"party_name":"[New Campaign Name]","characters":[{"name":"[Hero]","class":"[Class]","max_hp":10}]}'
   ```
   Manual alternative:
   ```bash
   mkdir -p games/[new_campaign_name]/save_state
   mkdir -p games/[new_campaign_name]/logs
   mkdir -p games/[new_campaign_name]/characters
   mkdir -p games/[new_campaign_name]/session_logs
   ```

3. **Configure AI settings:**
   - Env vars at server start (`DND_AI_URL`, `DND_AI_MODEL`), or
   - GUI ⚙️ Settings → 🔗 AI tab (stores `aiUrl`/`aiModel` in the campaign's state.json)

4. **Draft Initial Campaign README:**
   - Setting description (era, world tone)
   - Hook/introductory plot point
   - Place to add characters as they're created

5. **Initialize Session State:**
   ```json
   {
     "campaign_id": "NEW_ID",
     "session_sequence_number": 0,
     "current_session": {
       "status": "initializing",
       "session_title": "[Campaign Name] - Beginning"
     },
     "characters": [],
     "world_state": {}
   }
   ```

6. **Create Initial Adventure Log Entry:**
   ```markdown
   # Adventure Log - [Campaign Name]

   ## Session YYYY-MM-DD - Prologue: [Session Title]
   
   ### Scene:
   [Description of opening scene]
   
   ### Plot Hook:
   [Opening hook or inciting incident]
   ```

---

## Session End Handling

**Before ending session (AI detects natural break):**

1. **Save Current State:**
   - Write updated `session_data.json` with current save timestamp
   - Record character HP, equipment, level changes
   - Update world_state with any new plot developments
   - Note unresolved threads in `gameplay_notes`

2. **Generate Session Summary Log:**
   - Save to `session_logs/session_[number].md`
   - Include key events, discoveries, plot advancement
   - Write 2-3 sentence "what happened" summary

3. **Prompt User for Next Steps:**
   > "**Session Saved!** What would you like to do next?
   > 
   > - [Y] Continue playing from this save (next time)
   > - [R] Reset character progression, keep storyline context
   > - [N] Start fresh session at same point
   > - [C] Create new campaign
   > - [E] End campaign/archive this adventure"

---

## Error Handling During Session Startup

| Error | Likely Cause | AI Response | Solution |
|-------|--------------|-------------|----------|
| "Save file not found" | Campaign directory doesn't exist or was deleted | Check `GET /api/campaigns` for valid campaigns. If campaign missing, offer to create new one. | Create new campaign via `POST /api/campaign/new` if appropriate |
| "Character stats corrupted" | Invalid JSON in character file | Try loading backup from save_state/, offer reset option | Reset character to base stats with same class/level |
| "No active characters found" | Campaign exists but no characters created yet | Offer to help create first character or start solo campaign | Guide user through character creation template |
| "Timestamp too old (>30 days)" | Very old save from previous session | Warn user about stale data, offer earlier backups or fresh start | Reload from last known good backup if available |

---

## Quality Checklist for AI During Session Startup

Before responding to user after session load:

- [ ] Verified campaign directory exists and is accessible
- [ ] Loaded character states successfully (valid JSON, correct structure)
- [ ] Summarized current location and situation clearly
- [ ] Presented 2-3 actionable choices or prompt for user input
- [ ] Narrative context matches saved world state
- [ ] Timestamps updated appropriately
- [ ] No obvious data corruption detected

**AI Must NOT:**
- Assume user wants to continue without checking
- Skip loading save state files blindly
- Ignore character sheet updates since last session
- Continue narrative with missing or incorrect context information

---

## Quick Reference Commands

For AI internal processing (not user-facing):

```bash
# Load campaign state (conceptual for AI)
LOAD_CAMPAIGN(campaign_id)

# List active characters
LIST_CHARACTERS(campaign_directory="/path/to/campaign")

# Generate session context summary  
GENERATE_CONTEXT_SUMMARY(session_number=last_session_num)

# Present user choices based on loaded state
PRESENt_USER_CHOICES(scene_summary, character_status, world_state)

# Save updated game state
SAVE_GAME_STATE(campaign_id, save_timestamp, characters_list, world_state)
```

---

## Session Flow Diagram (Conceptual)

```
User Request → Check if existing campaign exists
              ↓
         Load campaign directory
              ↓
    ┌────────┴────────┐
    ↓                  ↓
Existing Campaign?  New Campaign Request?
    ↓                  ↓
Load state          Create new structure
Update timestamps   Write config files
                     Draft initial README
                 Initialize session state
                     Prompt user for details
              ↓
         Present current situation summary
              ↓
         Offer action choices to user
              ↓
         Generate immersive opening scene
              ↓
    ┌────────┴─────────┐
    ↓                  ↓
Combat Start       Exploration
    ↓                  ↓
Roll combat         Describe surroundings
  dice               Present opportunities
    ↓                  ↓
Present options      User makes choice
    ↓                  ↓
Process resolution   Generate narrative response
    ↓                  ↓
Update game state    Save progress if natural break
```

---

## Session Initialization Examples

### Example 1: Returning Player (Simple Return)

**User:** "Continue playing"

**AI Action:** Load campaign state, generate summary, present current scene.

**Sample AI Response:**
> **Welcome back to Campaign One!**
> 
> **Last Location**: The Sunken Temple of Moradin
> **Current Situation**: You're standing in the temple's main chamber. Ancient runes glow beneath your feet, and you can hear chanting from the shadows above.
> 
> **Your Character**: Elara Windcaller (Wild Sorcerer 3) - Level 3, Half-elven female
> 
> What would you like to do?

### Example 2: User Starting First Session of New Campaign

**User:** "Create a new campaign called 'Dragon's Rest'"

**AI Action:** Create directory structure, config files, draft initial README, prompt for setting details.

### Example 3: User Wants Solo Adventure (No Other Players)

**AI Approach:**
- Treat character as only active participant
- NPC responses are still generated with personality
- Narrative focuses on exploration and solo encounters
- Offer companion NPCs if user wants them (rogue contacts, summoned creatures, etc.)

---

## Privacy and Data Handling Notes

- Never store user's personal information in campaign files
- Don't reveal other users' characters/details without permission
- Prompt users before deleting sensitive campaign content
- Follow any privacy preferences expressed during session setup

---

## Testing Your Setup

**Before First Use:**

1. Verify all directories exist in target location
2. Test loading a sample campaign's save state
3. Confirm character sheets load without errors
4. Check that config files are valid JSON
5. Run through the workflow mentally with mock data

**Validation Commands (if using script automation later):**
```bash
# Check directory structure exists
test -d "games/campaign_one/save_state" && echo "OK"

# Validate campaign state JSON
python3 -m json.tool games/campaign_one/save_state/state.json > /dev/null && echo "Valid JSON"

# List campaign count
ls -d games/*/save_state 2>/dev/null | wc -l
```

---

## Version Info

- **Document Version**: 1.0.0
- **Project Location**: `"DnD/"
- **Last Updated**: 2026-12-25
- **Recommended Use**: AI assistants managing DnD campaigns with session persistence
