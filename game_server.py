#!/usr/bin/env python3
"""
AI D&D Game Backend Server
===========================
Provides API endpoints for the HTML GUI to interact with game state.

Usage:
    python3 game_server.py [port]

Endpoints:
    GET  /api/scenes            - List all saved scenes
    GET  /api/tiles             - Terrain tile registry
    GET  /api/campaigns         - List saved campaigns + active one
    GET  /api/status            - Game status (party, position, AI connection)
    POST /api/generate          - Generate a new AI scene
    POST /api/action            - Narrate a player action
    POST /api/move              - Move the party one tile N/S/E/W
    POST /api/config            - Update AI connection settings
    POST /api/save              - Save current state
    POST /api/campaign/new      - Create a new campaign from the GUI form
    POST /api/campaign/switch   - Activate an existing campaign
    POST /api/campaign/delete   - Delete a campaign's save data
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
import re
import sys
import urllib.request
import urllib.error
from datetime import datetime
import random
from tile_registry import classify_terrain, tile_for_terrain, is_underground_terrain, TERRAIN_TILES

# Get project root relative to this file so the game runs from anywhere
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
GAMES_DIR = os.path.join(PROJECT_ROOT, 'games')
ACTIVE_CAMPAIGN_FILE = os.path.join(GAMES_DIR, 'active_campaign.txt')
CAMPAIGN_NAME_RE = re.compile(r'^[A-Za-z0-9_-]{1,64}$')


def slugify_campaign(name):
    """Turn a party name into a safe directory/file name (spaces -> underscores)."""
    name = (name or '').strip().replace(' ', '_')
    name = ''.join(c if (c.isalnum() or c in '_-') else '' for c in name)
    return (name or 'campaign').lower()


def active_campaign():
    """Return the active campaign name (defaults to 'campaign_one')."""
    try:
        with open(ACTIVE_CAMPAIGN_FILE) as f:
            name = f.read().strip()
        if name and CAMPAIGN_NAME_RE.match(name):
            return name
    except FileNotFoundError:
        pass
    return 'campaign_one'


def set_active_campaign(name):
    os.makedirs(GAMES_DIR, exist_ok=True)
    with open(ACTIVE_CAMPAIGN_FILE, 'w') as f:
        f.write(name)


def campaign_save_path(name=None):
    name = name or active_campaign()
    return os.path.join(GAMES_DIR, name, 'save_state')

# Default remote AI host (Ollama OpenAI-compatible API)
DEFAULT_AI_URL = os.environ.get('DND_AI_URL', 'http://192.168.0.105:11434/v1')
DEFAULT_AI_MODEL = os.environ.get('DND_AI_MODEL', 'qwen4:35b-a3b-q4_K_M')

# Default game state
DEFAULT_STATE = {
    'scenes': [],
    'current_scene': None,
    'party': [
        {'name': 'Kaelen', 'class': 'Fighter', 'hp': 25, 'max_hp': 40},
        {'name': 'Lyra', 'class': 'Rogue', 'hp': 17, 'max_hp': 30},
        {'name': 'Finnian', 'class': 'Wizard', 'hp': 11, 'max_hp': 25},
        {'name': 'Thalia', 'class': 'Cleric', 'hp': 21, 'max_hp': 40}
    ],
    'actions_taken': [],
    'party_position': [0, 0],
    'movement_log': []
}

# Classic D&D ability scores per default character (STR/DEX/CON/INT/WIS/CHA)
DEFAULT_STATS = {
    'Kaelen':  {'STR': 16, 'DEX': 12, 'CON': 14, 'INT': 10, 'WIS': 10, 'CHA': 12},
    'Lyra':    {'STR': 10, 'DEX': 16, 'CON': 12, 'INT': 12, 'WIS': 10, 'CHA': 10},
    'Finnian': {'STR': 8, 'DEX': 12, 'CON': 10, 'INT': 16, 'WIS': 13, 'CHA': 10},
    'Thalia':  {'STR': 11, 'DEX': 10, 'CON': 12, 'INT': 10, 'WIS': 16, 'CHA': 14},
}

# Classic D&D race and starting inventory per default character
DEFAULT_RACES = {'Kaelen': 'Human', 'Lyra': 'Halfling', 'Finnian': 'High Elf', 'Thalia': 'Human'}
DEFAULT_INVENTORY = {
    'Kaelen': ['Longsword', 'Shield', 'Chain Mail', 'Explorer\'s Pack', 'Healing Potion x2'],
    'Lyra': ['Shortbow', 'Dagger x2', 'Thieves\' Tools', 'Rope', 'Grappling Hook'],
    'Finnian': ['Spellbook', 'Component Pouch', 'Arcane Focus (crystal)', 'Scrolls x3'],
    'Thalia': ['Mace', 'Holy Symbol', 'Scale Mail', 'Healing Potion x3'],
}

def normalize_party(party):
    """Fill in missing stats/race/inventory on party members so the GUI always has full details."""
    for ch in party or []:
        name = ch.get('name', '')
        if not ch.get('stats') and name in DEFAULT_STATS:
            ch['stats'] = dict(DEFAULT_STATS[name])
        if not ch.get('race'):
            ch['race'] = DEFAULT_RACES.get(name, 'Human')
        if not ch.get('inventory'):
            ch['inventory'] = list(DEFAULT_INVENTORY.get(name, ['Explorer\'s Pack']))
        ch.setdefault('hp', 0)
        ch.setdefault('max_hp', 10)
    return party

def load_state():
    """Load game state from the active campaign's save file or create default."""
    save_dir = campaign_save_path()
    try:
        with open(os.path.join(save_dir, 'state.json'), 'r') as f:
            state = json.load(f)
            normalize_party(state.get('party'))
            return state
    except FileNotFoundError:
        os.makedirs(save_dir, exist_ok=True)
        state = json.loads(json.dumps(DEFAULT_STATE))
        save_state(state)
        return state

def save_state(state):
    """Save game state to the active campaign's file."""
    save_dir = campaign_save_path()
    os.makedirs(save_dir, exist_ok=True)
    with open(os.path.join(save_dir, 'state.json'), 'w') as f:
        json.dump(state, f, indent=2)


def delete_campaign_data(name):
    """Remove a campaign's save data entirely."""
    import shutil
    save_dir = campaign_save_path(name)
    removed = False
    if os.path.isdir(save_dir):
        shutil.rmtree(save_dir)
        removed = True
    return removed


def create_campaign(data):
    """Create a new campaign save file from the GUI form data, keyed by party name."""
    party_name = (data.get('party_name') or '').strip()
    if not party_name:
        return {'error': 'Party name is required'}
    slug = slugify_campaign(party_name)

    # Classic D&D character setup from the form
    characters = data.get('characters') or []
    party = []
    for ch in characters:
        if not isinstance(ch, dict):
            continue
        name = (ch.get('name') or '').strip() or 'Adventurer'
        cls = (ch.get('class') or 'Fighter').strip() or 'Fighter'
        try:
            max_hp = int(ch.get('max_hp') or 10)
        except (TypeError, ValueError):
            max_hp = 10
        party.append({'name': name, 'class': cls, 'hp': max_hp, 'max_hp': max_hp})
    normalize_party(party)
    if not party:
        party = json.loads(json.dumps(DEFAULT_STATE['party']))
        normalize_party(party)

    state = {
        'campaign': party_name,
        'created': datetime.now().isoformat(),
        'scenes': [],
        'current_scene': None,
        'party': party,
        'actions_taken': [],
        'party_position': [0, 0],
        'movement_log': [],
        'aiUrl': data.get('aiUrl') or DEFAULT_AI_URL,
        'aiModel': data.get('aiModel') or DEFAULT_AI_MODEL,
        'settings': {
            'campaign_name': party_name,
            'setting': (data.get('setting') or '').strip(),
            'tone': (data.get('tone') or '').strip(),
            'difficulty': (data.get('difficulty') or 'standard').strip(),
            'alignment': (data.get('alignment') or '').strip(),
            'rules': (data.get('rules') or '5e').strip(),
            'party_name': party_name,
            'notes': (data.get('notes') or '').strip(),
        },
    }

    save_dir = campaign_save_path(slug)
    os.makedirs(save_dir, exist_ok=True)
    with open(os.path.join(save_dir, 'state.json'), 'w') as f:
        json.dump(state, f, indent=2)

    set_active_campaign(slug)
    return {'success': True, 'campaign': slug, 'party_name': party_name, 'party_size': len(party)}

def get_ai_config():
    """Get AI connection config: env default, then per-request override, then saved config."""
    return {'aiUrl': DEFAULT_AI_URL, 'aiModel': DEFAULT_AI_MODEL}

def get_saved_ai_config():
    """Load AI URL/model from saved state file if present."""
    try:
        state = load_state()
        return {
            'aiUrl': state.get('aiUrl', DEFAULT_AI_URL),
            'aiModel': state.get('aiModel', DEFAULT_AI_MODEL),
        }
    except Exception:
        return {'aiUrl': DEFAULT_AI_URL, 'aiModel': DEFAULT_AI_MODEL}

def chat_completion(prompt, ai_url=None, model=None, temperature=0.8, max_tokens=300, timeout=60):
    """Call a remote OpenAI-compatible chat API (e.g. Ollama /v1/chat/completions).

    Returns the assistant content string, or raises on failure.
    """
    cfg = get_saved_ai_config()
    ai_url = ai_url or cfg['aiUrl']
    model = model or cfg['aiModel']
    url = ai_url.rstrip('/') + '/chat/completions'
    payload = json.dumps({
        'model': model,
        'messages': [{'role': 'user', 'content': prompt}],
        'temperature': temperature,
        'stream': False,
    }).encode()
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        result = json.loads(resp.read().decode())
    return result.get('choices', [{}])[0].get('message', {}).get('content', '').strip()


def fallback_scene(prompt=''):
    """Rule-based scene when AI is unavailable."""
    terrain = classify_terrain(prompt)
    tile = tile_for_terrain(terrain)
    return {
        'id': datetime.now().timestamp(),
        'icon': tile['icon'],
        'terrain': tile['terrain'],
        'underground': is_underground_terrain(tile['terrain']),
        'name': tile['label'] + ' Region',
        'description': f"Exploring the {tile['label'].lower()} tile",
        'coordinates': [round(random.uniform(10, 90), 2), round(random.uniform(10, 90), 2)],
        'ai_used': False,
    }

def find_open_cell(scenes, x, y):
    """Find an unoccupied grid cell, spiraling outward from (x, y)."""
    occupied = {(s['grid'][0], s['grid'][1]) for s in scenes if s.get('grid')}
    if (x, y) not in occupied:
        return [x, y]
    for radius in range(1, 20):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if max(abs(dx), abs(dy)) != radius:
                    continue
                cand = [x + dx, y + dy]
                if tuple(cand) not in occupied:
                    return cand
    return [x, y]

def scene_at(scenes, grid):
    """Return the scene occupying grid cell (x, y), if any."""
    for s in scenes:
        if s.get('grid') == grid:
            return s
    return None

DIRECTIONS = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}

def move_party(direction):
    """Move the party N/S/E/W one tile: visit an existing scene or create a new AI scene."""
    direction = (direction or '').lower()
    if direction not in DIRECTIONS:
        return {'error': f'Unknown direction: {direction}', 'valid_directions': list(DIRECTIONS)}
    dx, dy = DIRECTIONS[direction]
    state = load_state()
    scenes = state['scenes']
    pos = state.get('party_position', [0, 0])

    target = [pos[0] + dx, pos[1] + dy]
    scene = scene_at(scenes, target)
    created = False
    if scene is None:
        if len(scenes) >= 30:
            return {'error': 'World full (max 30 tiles)', 'party_position': pos}
        scene = generate_scene(f"tile {direction} of ({target[0]},{target[1]})")
        scene['grid'] = target
        scenes.append(scene)
        created = True

    state['party_position'] = target
    state['current_scene'] = scene.get('id')
    state.setdefault('movement_log', []).append({'from': pos, 'to': target, 'direction': direction})
    state['movement_log'] = state['movement_log'][-50:]
    save_state(state)

    return {
        'success': True,
        'direction': direction,
        'from': pos,
        'to': target,
        'created': created,
        'scene': scene,
        'party_position': target,
    }

def extract_terrain(content):
    """Return the terrain key matching the start of an AI scene response.

    The generation prompt asks the model to open with `TERRAIN: <name>` using a
    canonical terrain from the tile registry. We parse that marker first; if it
    is missing or unrecognized we fall back to keyword-classifying the response
    text so every scene still maps to a known map tile terrain.
    """
    text = (content or '').strip()
    m = re.match(r'\s*TERRAIN\s*:\s*([A-Za-z _-]+)', text, flags=re.IGNORECASE)
    if m:
        key = m.group(1).strip().lower().replace(' ', '_').replace('-', '_')
        if key in TERRAIN_TILES:
            return key
    return classify_terrain(text)

def generate_scene(prompt=''):
    """Generate a new scene with the remote AI host, falling back to rule-based scenes."""
    try:
        terrain_vocab = ', '.join(sorted(TERRAIN_TILES))
        content = chat_completion(
            f"You are a Dungeon Master for a fantasy D&D campaign. Describe a new location in 2-3 vivid sentences. "
            f"Theme/prompt: {prompt}. Begin your reply with a line formatted exactly as "
            f"`TERRAIN: <terrain>` where <terrain> is ONE of these terrain types: {terrain_vocab}. "
            f"Then write the description as plain prose. No JSON.",
            temperature=0.9, max_tokens=300)
        if content:
            terrain = extract_terrain(content)
            tile = tile_for_terrain(terrain)
            return {
                'id': datetime.now().timestamp(),
                'icon': tile['icon'],
                'terrain': tile['terrain'],
                'underground': is_underground_terrain(tile['terrain']),
                'name': (prompt.split(' tile ')[0] if ' tile ' in prompt else (prompt or 'Unknown Region')).strip().title()[:48] or 'Unknown Region',
                'description': content,
                'coordinates': [round(random.uniform(10, 90), 2), round(random.uniform(10, 90), 2)],
                'ai_used': True,
            }
    except Exception as e:
        print(f"AI scene generation failed ({e}), using fallback", file=sys.stderr)
    return fallback_scene(prompt)

def execute_action(action, prompt='', scene_context=None):
    """Execute a player action; use the remote AI host for a response when available."""
    FALLBACK_RESULTS = {
        'explore': "Exploring the area... Hidden passages discovered! Ancient carvings tell tales of forgotten civilizations.",
        'rest': "Party rests by campfire. HP restored: +10 each character.",
        'trade': "Visited local merchants. Acquired potions, scrolls, and equipment.",
        'fight': "Combat encountered! Enemy defeated after intense battle. Rewards obtained.",
    }
    text = prompt or action
    if text:
        try:
            context = scene_context or 'a fantasy frontier'
            content = chat_completion(
                f"You are the Dungeon Master narrating a D&D session. Current scene: {context}. "
                f"The player says/does: {text}. Narrate the outcome in 2-3 vivid sentences.",
                temperature=0.7, max_tokens=250)
            if content:
                return {
                    'action': action,
                    'prompt': prompt,
                    'result': content,
                    'ai_used': True,
                    'timestamp': datetime.now().isoformat(),
                }
        except Exception as e:
            print(f"AI action failed ({e}), using fallback", file=sys.stderr)
    return {
        'action': action,
        'prompt': prompt,
        'result': FALLBACK_RESULTS.get(action, f"Action executed: {action}"),
        'ai_used': False,
        'timestamp': datetime.now().isoformat(),
    }

class GameHandler(BaseHTTPRequestHandler):
    """HTTP request handler for game API endpoints."""
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        pass  # Disable HTTP server logging
    
    def send_json(self, data, status=200):
        """Send JSON response (tolerating clients that disconnect early)."""
        try:
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())
        except (BrokenPipeError, ConnectionResetError):
            pass  # Client went away mid-response; nothing to do
    
    def do_GET(self):
        """Handle GET requests (get scenes, status)."""
        if '/api/scenes' in self.path:
            state = load_state()
            response = {
                'scenes': state['scenes'],
                'count': len(state['scenes']),
                'max_slots': 30
            }
            self.send_json(response)
        
        elif '/api/campaigns' in self.path:
            # List existing campaigns and the active one
            campaigns = []
            if os.path.isdir(GAMES_DIR):
                for entry in sorted(os.listdir(GAMES_DIR)):
                    path = os.path.join(GAMES_DIR, entry)
                    if os.path.isdir(path) and os.path.isfile(os.path.join(path, 'save_state', 'state.json')):
                        try:
                            with open(os.path.join(path, 'save_state', 'state.json')) as f:
                                st = json.load(f)
                        except Exception:
                            st = {}
                        campaigns.append({
                            'id': entry,
                            'party_name': (st.get('settings') or {}).get('party_name', entry),
                            'scenes': len(st.get('scenes', [])),
                            'party_size': len(st.get('party', [])),
                            'created': st.get('created', ''),
                        })
            self.send_json({'campaigns': campaigns, 'active': active_campaign()})

        elif '/api/tiles' in self.path:
            # Terrain tile registry for the world map
            from tile_registry import TERRAIN_TILES
            self.send_json({'tiles': TERRAIN_TILES, 'count': len(TERRAIN_TILES)})

        elif '/api/status' in self.path:
            state = load_state()
            ai_ok = False
            ai_url = get_saved_ai_config()['aiUrl'].rstrip('/')
            # Ollama exposes model list at /api/tags (not under the /v1 prefix)
            probe = ai_url.replace('/v1', '') + '/api/tags' if ai_url.endswith('/v1') else ai_url + '/v1/models'
            try:
                urllib.request.urlopen(
                    urllib.request.Request(probe),
                    timeout=3)
                ai_ok = True
            except Exception:
                pass
            response = {
                'status': 'online',
                'total_scenes': len(state['scenes']),
                'ai_connected': ai_ok,
                'ai_url': get_saved_ai_config()['aiUrl'],
                'ai_model': get_saved_ai_config()['aiModel'],
                'party_position': load_state().get('party_position', [0, 0]),
                'campaign': active_campaign(),
                'party': load_state().get('party', []),
                'version': '1.0.0'
            }
            self.send_json(response)
        
        elif self.path == '/':
            # Serve HTML GUI from web root
            html_path = f'{PROJECT_ROOT}/interactive_html.html'
            if os.path.exists(html_path):
                with open(html_path, 'r') as f:
                    html_content = f.read()
                self.send_response(200)
                self.send_header('Content-Type', 'text/html')
                self.end_headers()
                self.wfile.write(html_content.encode())
        
        else:
            self.send_json({'error': 'Not found'}, 404)
    
    def do_POST(self):
        """Handle POST requests (actions, generation)."""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else ''
        
        data = json.loads(body.decode()) if body else {}
        action_type = data.get('action', '')
        
        if '/api/generate' in self.path:
            # Generate new scene
            prompt = data.get('prompt', 'mountain')
            scene = generate_scene(prompt)
            
            state = load_state()
            if len(state['scenes']) < 30:  # Max 30 scenes
                state['scenes'].append(scene)
                save_state(state)
                
                response = {
                    'success': True,
                    'scene': scene,
                    'total_count': len(state['scenes'])
                }
            else:
                response = {'error': 'Maximum scene limit reached', 'count': 30}
            
            self.send_json(response)
        
        elif '/api/action' in self.path:
            # Execute action (route prompt into action type when action omitted)
            prompt = data.get('prompt', '')
            action = action_type or ('custom' if prompt else '')
            result = execute_action(action, prompt, data.get('scene_context'))
            self.send_json(result)

        elif '/api/campaign/new' in self.path:
            # Create a new campaign from the form; saves under the party name
            result = create_campaign(data)
            self.send_json(result)

        elif '/api/campaign/delete' in self.path:
            # Remove all save data for a campaign (defaults to the active one)
            name = data.get('campaign') or active_campaign()
            slug = slugify_campaign(name)
            was_active = (slug == active_campaign())
            removed = delete_campaign_data(slug)
            # If we deleted the active campaign, reset the active pointer
            if was_active:
                try:
                    os.remove(ACTIVE_CAMPAIGN_FILE)
                except FileNotFoundError:
                    pass
            self.send_json({'success': removed, 'campaign': slug, 'removed': removed, 'deleted_active': was_active})

        elif '/api/campaign/switch' in self.path:
            # Activate an existing campaign
            name = slugify_campaign(data.get('campaign') or '')
            if not os.path.isfile(os.path.join(campaign_save_path(name), 'state.json')):
                self.send_json({'error': 'Campaign not found'}, 404)
            else:
                set_active_campaign(name)
                self.send_json({'success': True, 'campaign': name})

        elif '/api/move' in self.path:
            # Move party north/south/east/west one tile
            result = move_party(data.get('direction', ''))
            self.send_json(result)

        elif '/api/config' in self.path:
            # Persist AI connection config (aiUrl / aiModel)
            state = load_state()
            state['aiUrl'] = data.get('aiUrl', state.get('aiUrl', DEFAULT_AI_URL))
            state['aiModel'] = data.get('aiModel', state.get('aiModel', DEFAULT_AI_MODEL))
            save_state(state)
            self.send_json({'success': True, 'aiUrl': state['aiUrl'], 'aiModel': state['aiModel']})

        elif '/api/save' in self.path:
            # Save client-provided state (scenes/party) into state file
            state = load_state()
            if 'scenes' in data:
                state['scenes'] = data['scenes']
            if 'party' in data:
                state['party'] = data['party']
            save_state(state)
            self.send_json({'success': True, 'count': len(state.get('scenes', []))})

        else:
            self.send_json({'error': 'Not found'}, 404)

    def do_OPTIONS(self):
        """Handle CORS preflight."""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def main():
    """Start the game server."""
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    
    server = HTTPServer(('localhost', port), GameHandler)
    print(f"\n🎮 AI D&D Game Server Started")
    print(f"   Port: {port}")
    print(f"   Base URL: http://localhost:{port}")
    print(f"   API endpoints: /api/scenes, /api/tiles, /api/campaigns, /api/status (GET)")
    print(f"                  /api/generate, /api/action, /api/move, /api/config, /api/save,")
    print(f"                  /api/campaign/new, /api/campaign/switch, /api/campaign/delete (POST)")
    print()
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\nServer stopped.")

if __name__ == '__main__':
    import sys
    main()
