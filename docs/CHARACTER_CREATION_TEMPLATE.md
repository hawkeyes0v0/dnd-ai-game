# Character Creation Template for AI

## Overview
This template guides an AI assistant through creating a new player character for a DnD campaign while maintaining consistency with the campaign's setting and mechanics.

---

## Step 1: Review Campaign Context

**Location:** `[campaign_directory]/README.md`

**AI Actions:**
1. Open and read the campaign's README.md
2. Identify:
   - Setting (world, era, tone)
   - Existing characters' styles
   - Any specific themes or constraints
3. Note current party composition (from `GET /api/status` or the campaign state.json)

**Decision Points:**
- Is this a new character slot?
- Replacing an existing character?
- Solo play or multiplayer?

---

## Step 2: Determine Character Concept

### Ask User for Concept (if not provided):
1. **Name**: What's the character's name?
2. **Race/Species**: 
   - Standard D&D races: Human, Elf, Dwarf, Halfling, Tiefling, etc.
   - Custom options if campaign allows
3. **Class**: Fighter, Wizard, Rogue, Cleric, Druid, Bard, Ranger, Paladin, Monk, Sorcerer, Warlock, Artificer, Barbarian (EDD)
4. **Background**: Noble, Urban, Criminal, Sallow, Sage, Acolyte, Soldier, Outlander, Guild Artist, Hermit, etc.
5. **Alignment**: Lawful Neutral, Chaotic Evil, etc.
6. **Personality Traits** (2-3): Brief description of character's personality
7. **Ideal/Bond/Flaw** (from Player's Handbook)

### AI Guidelines:
- Suggest 2-3 concepts if user provides minimal input
- Keep suggestions compatible with campaign themes
- Consider existing party composition (avoid redundant roles if helpful)

---

## Step 3: Generate Character Statistics

### For 5th Edition D&D:

**AI Calculation Tasks:**
1. **Ability Scores**:
   - Method: Standard array (15, 14, 13, 12, 10, 8), point buy, or rolled dice
   - Match scores to character concept (e.g., high STR for warrior)
   - Document the method used

2. **Proficiencies**:
   - Class abilities, saving throws, skills
   - Race-specific bonuses
   - Equipment from starting kit

3. **Hit Points**:
   - Max: `d10` + `CON modifier` (average for calculation)
   - Document starting HP and max level potential

**AI Format:**
```json
{
  "name": "[Character Name]",
  "race": "[Race]",
  "class": "[Class]",
  "level": 1,
  "background": "[Background]",
  "alignment": "[Alignment]",
  "personality_traits": ["trait1", "trait2"],
  "ability_scores": {
    "str": [score],
    "dex": [score],
    "con": [score],
    "int": [score],
    "wis": [score],
    "cha": [score]
  },
  "proficiencies": {
    "saving_throws": ["saving_throw1", "saving_throw2"],
    "skills": ["skill1", "skill2"]
  },
  "equipment": ["item1", "item2", ...]
}
```

**AI Validation:**
- Verify all stats match official rules
- Ensure proficiencies align with race + class
- Cross-reference ability score allocation logic

---

## Step 4: Character Appearance Description

### AI Writing Task:
Generate a vivid physical description including:
1. **Physical traits**: Height, weight, build, hair, eyes, skin
2. **Distinguishing features**: Scars, tattoos, marks, deformities (if any)
3. **Attire/clothing**: Typical outfit for the setting and background
4. **Mannerisms/quirks**: How they carry themselves, gestures

### Style Guidelines:
- Match campaign tone (grimdark, heroic fantasy, comedic)
- Keep descriptions consistent with character's background
- Be respectful but don't shy away from distinctive features
- 3-5 sentences typical length

---

## Step 5: Generate Character Backstory

### AI Writing Tasks:

**Structure:**
1. **Early Life**: Where/when born, family background
2. **Key Events**: Major life moments that shaped them
3. **Turning Point**: What led to becoming an adventurer
4. **Current Motivation**: Why they're joining this campaign

### Style Guidelines:
- 200-400 words typical length
- Voice matches character personality (arrogant NPC vs humble scholar)
- Include hooks for campaign integration
- Keep relevant details but avoid overwhelming backstory dumps

**AI Integration Check:**
- Does this backstory fit the campaign's world?
- Are there potential plot threads to develop?
- Is there room for character growth arcs?

---

## Step 6: Create Character Sheet Template

### File Location: `[campaign_directory]/characters/[character_name].json`

**Template Structure:**
```json
{
  "metadata": {
    "campaign_id": "[campaign_slug]",
    "created_at": "[timestamp]",
    "last_updated": "[timestamp]",
    "creator": "AI_Assistant"
  },
  "name": "[Character Name]",
  "stats": {
    "race": "[Race]",
    "class": "[Class] [Level]",
    "background": "[Background]",
    "alignment": "[Alignment]"
  },
  "abilities": {
    "strength": [score],
    "dexterity": [score],
    "constitution": [score],
    "intelligence": [score],
    "wisdom": [score],
    "charisma": [score]
  },
  "proficiencies": {
    "saving_throws": [],
    "skills": []
  },
  "equipment": [],
  "combat": {
    "hit_points_current": [],
    "hit_points_max": [],
    "armor_class": []
  },
  "traits": {
    "personality": [],
    "ideal": "",
    "bond": "",
    "flaw": ""
  },
  "appearance": {
    "physical_description": "",
    "clothing_gear": "",
    "mannerisms": ""
  },
  "backstory": {
    "summary": "",
    "timeline": [],
    "connections": []
  },
  "gameplay_notes": [],
  "session_history": []
}
```

**AI Population:**
- Fill all required fields
- Leave optional sections empty if not applicable
- Use the campaign slug (party name) as the campaign identifier
- Set created_at timestamp automatically

---

## Step 7: Generate Session 0 Summary (Optional)

### AI Writing Task:
Create a summary of "Session 0" - typically where characters are introduced to the world and each other.

**File Location:** `[campaign_directory]/session_logs/session_0_[character_name].md`

**Template:**
```markdown
# Session 0 - [Character Name] Introduction

## Date: [YYYY-MM-DD]
## Purpose: Character introduction and party bonding

### Activities
- [Brief description of activities]

### NPCs Introduced
- [NPC names and roles]

### Plot Hooks Established
- [Potential hooks from character backstory]

### Notes for Future Sessions
- [Important reminders or setup notes]
```

---

## Step 8: Validate with Campaign Rules

### AI Checklist:
1. **Campaign Restrictions**: Any house rules or setting restrictions?
2. **Power Balance**: Does this character fit the party's power level?
3. **Story Integration**: Can their backstory integrate with campaign plot?
4. **Resource Availability**: Are needed items/mounts available in current setting?

### AI Actions if Issues Found:
- Suggest alternatives for problematic choices
- Note restrictions in `gameplay_notes` section
- Recommend modifications to backstory or equipment

---

## Step 9: Review and Submit

### Final AI Tasks:
1. Verify all JSON fields are properly formatted
2. Check timestamps match current time
3. Ensure file paths reference correct campaign directory
4. Confirm character sheet includes all required sections
5. Save as `[campaign_directory]/characters/[character_name].json`

---

## Special Considerations for AI

### For Multiplayer Campaigns:
- Suggest character concepts that complement existing party roles
- Avoid redundancy unless desired by players
- Ensure diverse playstyles and abilities

### For Solo Play (AI Dungeon Master):
- Create a broader range of viable options
- Consider the AI's narrative needs
- Provide more detailed mechanical stats for automation

### Tone Matching:
- **Heroic**: Emphasize positive traits, avoid edgy flaws
- **Grimdark**: Can include darker backstory elements
- **Comedic**: Allow whimsical or absurd choices

---

## Quality Checklist for AI

Before creating a character:
- [ ] Character concept aligns with campaign theme
- [ ] Statistics follow 5th edition rules correctly
- [ ] Backstory is appropriately detailed (not too brief, not novel-length)
- [ ] Appearance description vivid but concise
- [ ] JSON structure valid and complete
- [ ] File paths correct relative to campaign directory
- [ ] All required fields populated with appropriate values

After creation:
- [ ] Save character sheet file
- [ ] Log any decisions or modifications made
- [ ] Note any player feedback received (if applicable)

---

## Example Character Creation Request Format

**User Input:**
> "I want to play a human wizard who was a former librarian but now seeks forbidden knowledge. I don't mind if it's slightly edgy, just keep them competent but not overpowered."

**AI Response Expected:**
1. Create human wizard concept with library background
2. Suggest ability scores favoring INT/CHA
3. Recommend appropriate spells and equipment
4. Write backstory focusing on knowledge-hungry theme
5. Generate physical description matching scholarly-but-driven archetype
6. Output complete JSON character sheet to designated file
7. Note any restrictions or recommendations in gameplay_notes
