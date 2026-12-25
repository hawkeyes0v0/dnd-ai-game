# 📡 REST API Reference for AI D&D Game Server

## Overview

The game server exposes a RESTful API for controlling gameplay, scene generation, and state management. All endpoints return JSON responses and support CORS headers.

**Base URL**: `http://localhost:[PORT]/` (replace [PORT] with your server port)

## Endpoints

### 1. GET / - Serve Web GUI

Returns the HTML file for the game interface in a browser.

**Request:**
```bash
curl http://localhost:8090/
```

**Response:** HTTP 200 with HTML content type

---

### 2. GET /api/scenes - List All Scenes

Retrieve all currently generated scenes in the world map.

**Request:**
```bash
curl http://localhost:8090/api/scenes
```

**Response (HTTP 200):**
```json
{
  "scenes": [
    {
      "id": 1798146351.600642,
      "icon": "⛰️",
      "name": "Mountain Region",
      "description": "Exploring the Mountain Region",
      "coordinates": [
        86.21069929355374,
        31.4429649042452
      ]
    }
  ],
  "count": 1,
  "max_slots": 30
}
```

**Fields:**
- `scenes`: Array of scene objects (max 30)
- `id`: Unique timestamp-based identifier
- `icon`: Emoji representation of the location
- `name`: Human-readable location name
- `description`: Full description text
- `coordinates`: [x, y] position on world map (1-100 scale)

**Error Cases:**
- No scenes yet: `"scenes": []` with `count: 0`

---

### 3. POST /api/generate - Generate New Scene

Create a new scene in the world map using AI or fallback generation.

**Request (HTTP 200):**
```bash
curl -X POST http://localhost:8090/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "forest"}'
```

Or with full prompt:
```bash
curl -X POST http://localhost:8090/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "I come across an ancient forest with glowing mushrooms"}'
```

**Response (HTTP 200):**
```json
{
  "success": true,
  "scene": {
    "id": 1798146385.974008,
    "icon": "🌲",
    "name": "Forest Domain",
    "description": "Exploring the Forest Domain",
    "coordinates": [
      27.944472568547702,
      32.93192600563421
    ]
  },
  "total_count": 2
}
```

**Parameters:**
- `prompt` (string): Description or keywords for scene generation
  - Keywords like "forest", "mountain", "ruins" determine scene type
  - Free text prompts are also accepted

**Fallback Behavior:**
- If no remote AI configured: Uses predefined scene templates
- If API connection fails: Graceful degradation to rule-based generation
- Response includes generated scene data regardless of source

**Error Cases:**
- Scene limit reached (30 max): `{"error": "Maximum scene limit reached", "count": 30}`

---

### 4. POST /api/action - Process Player Action

Execute a player action or command and return the result.

**Request (HTTP 200):**
```bash
curl -X POST http://localhost:8090/api/action \
  -H "Content-Type: application/json" \
  -d '{"prompt": "I examine the ancient well for signs of life"}'
```

Or simplified without context:
```bash
curl -X POST http://localhost:8090/api/action \
  -H "Content-Type: application/json" \
  -d '{"action": "explore"}'
```

**Response (HTTP 200):**
```json
{
  "action": "",
  "result": "Exploring the area... Hidden passages discovered! Ancient carvings tell tales of forgotten civilizations.",
  "ai_used": false,
  "timestamp": "2026-12-24T14:06:26.140443"
}
```

**Parameters:**
- `prompt` (string): Action description and context (recommended)
- `action` (string, optional): Predefined action type ("explore", "rest", etc.)
- `scene_context` (string, optional): Current scene description for AI responses

**Response Fields:**
- `action`: Original action trigger
- `result`: Result message from game server or AI
- `ai_used`: Boolean indicating if remote AI was used
- `timestamp`: ISO 8601 timestamp of execution

**AI Integration:**
- When remote AI is configured, generates custom responses based on scene context
- Fallback to predefined messages when AI unavailable

---

### 5. POST /api/move - Move Party (Tile Grid)

Move the party one tile north/south/east/west. Moving into an undiscovered
tile generates a new AI scene; moving into an explored tile revisits it.

**Request:**
```bash
curl -X POST http://localhost:8090/api/move \
  -H "Content-Type: application/json" \
  -d '{"direction": "north"}'
```

**Response (HTTP 200):**
```json
{
  "success": true,
  "direction": "north",
  "from": [0, 0],
  "to": [0, -1],
  "created": true,
  "scene": { "id": 123.0, "name": "...", "description": "...", "grid": [0, -1] },
  "party_position": [0, -1]
}
```

Valid directions: `north`, `south`, `east`, `west`.

---

### 6. GET /api/tiles - Terrain Tile Registry

Returns all 36 canonical terrain tiles (icon + label) used for the world map.

**Request:**
```bash
curl http://localhost:8090/api/tiles
```

**Response (HTTP 200):**
```json
{
  "tiles": {
    "plains": {"icon": "🌾", "label": "Plains"},
    "forest": {"icon": "🌲", "label": "Forest"},
    "castle": {"icon": "🏰", "label": "Castle"}
  },
  "count": 36
}
```

---

### 7. POST /api/save - Save Game State

Persist current game state to file storage.

**Request (HTTP 200):**
```bash
curl -X POST http://localhost:8090/api/save \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Response (HTTP 200):**
```json
{
  "success": true,
  "message": "Game state saved",
  "timestamp": "2026-12-24T14:07:30.000000"
}
```

**Parameters:**
- Optional JSON object with current state (usually not needed - auto-saves)

---

### 8. GET /api/status - Game Status

Returns the current game status: online state, scene count, AI connection details, party (name, class, HP, stats, race, inventory), party position, and the active campaign name.

**Request (HTTP 200):**
```bash
curl http://localhost:8090/api/status
```

---

### 9. GET /api/campaigns - List Campaigns

List all saved campaigns and which one is active.

**Request (HTTP 200):**
```bash
curl http://localhost:8090/api/campaigns
```

**Response (HTTP 200):**
```json
{
  "campaigns": [{"id": "slammo", "party_name": "Slammo", "scenes": 6, "party_size": 6, "created": "..."}],
  "active": "slammo"
}
```

---

### 10. POST /api/campaign/new - Create Campaign

Create a new campaign from the GUI's New Campaign form. The party name becomes the save directory name (`games/<party_name>/save_state/state.json`) and the new campaign becomes active.

**Request (HTTP 200):**
```bash
curl -X POST http://localhost:8090/api/campaign/new \
  -H "Content-Type: application/json" \
  -d '{
    "party_name": "The Dragon Slayers",
    "setting": "Forgotten Realms",
    "tone": "heroic",
    "difficulty": "standard",
    "rules": "5e",
    "alignment": "good",
    "characters": [{"name": "Kaelen", "class": "Fighter", "level": 1, "max_hp": 12, "race": "Human"}]
  }'
```

**Response (HTTP 200):**
```json
{"success": true, "campaign": "the_dragon_slayers", "party_name": "The Dragon Slayers", "party_size": 1}
```

---

### 11. POST /api/campaign/switch - Activate Campaign

Make an existing saved campaign the active one.

**Request (HTTP 200):**
```bash
curl -X POST http://localhost:8090/api/campaign/switch \
  -H "Content-Type: application/json" \
  -d '{"campaign": "slammo"}'
```

Returns `404` when the campaign does not exist.

---

### 12. POST /api/campaign/delete - Delete Campaign

Permanently remove a campaign's save data (defaults to the active campaign when `campaign` is omitted).

**Request (HTTP 200):**
```bash
curl -X POST http://localhost:8090/api/campaign/delete \
  -H "Content-Type: application/json" \
  -d '{"campaign": "slammo"}'
```

**Response (HTTP 200):**
```json
{"success": true, "campaign": "slammo", "removed": true, "deleted_active": true}
```

---

### 13. POST /api/config - Update Settings (Optional)

Update server configuration for AI connection or other settings.

**Request (HTTP 200):**
```bash
curl -X POST http://localhost:8090/api/config \
  -H "Content-Type: application/json" \
  -d '{
    "aiUrl": "http://192.168.0.105:11434/v1",
    "apiToken": "",
    "responseFormat": "markdown",
    "aiModel": "qwen4:35b-a3b-q4_K_M"
  }'
```

**Response (HTTP 200):**
```json
{
  "success": true,
  "message": "Configuration updated",
  "config": { ... saved config ... }
}
```

---

## Error Responses

### 400 Bad Request
Invalid JSON format or missing required fields:
```json
{
  "error": "Invalid request body",
  "message": "Expected JSON object with 'prompt' field"
}
```

### 413 Payload Too Large
Request exceeds size limits:
```json
{
  "error": "Payload too large"
}
```

### 500 Internal Server Error
Unexpected server error:
```json
{
  "error": "Internal server error",
  "message": "[Detailed error message]"
}
```

---

## Authentication

Currently no authentication required. For production deployment:

1. Add `Authorization: Bearer <token>` header
2. Implement token validation in GameHandler
3. Store tokens securely, never in client-side code

---

## CORS Configuration

All endpoints allow cross-origin requests:

```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, OPTIONS
Access-Control-Allow-Headers: Content-Type
```

---

## Rate Limiting

No strict rate limiting currently. For production:

- Implement token bucket algorithm
- Default: 100 requests/minute per IP
- Respond with `429 Too Many Requests` on limit exceeded

---

## Versioning

API version included in response headers:
```
X-API-Version: 1.0.0
X-API-Status: stable
```

To use a specific API version, query paths like `/api/v1/scenes`.

---

## Examples

### Generate scene with prompt
```javascript
fetch('/api/generate', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({prompt: 'ancient ruins'})
})
.then(r => r.json())
.then(console.log);
```

### Process action with context
```javascript
fetch('/api/action', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    prompt: 'I examine the ruins for traps',
    scene_context: 'Ancient stone archway with carved runes'
  })
})
.then(r => r.json());
```

---

## Testing API Locally

### Quick Test Commands
```bash
# List scenes
curl http://localhost:8090/api/scenes

# Generate new scene
curl -X POST http://localhost:8090/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt":"forest"}'

# Process action
curl -X POST http://localhost:8090/api/action \
  -H "Content-Type: application/json" \
  -d '{"prompt":"I explore the area"}'
```

---

## Support

For issues or feature requests, check:
- [GUIDE.md](./docs/GUIDE.md) for user documentation
- Project repository issues page
