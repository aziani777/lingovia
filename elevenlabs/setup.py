"""Create or update the Lingovia tutor agent on ElevenLabs.
Usage: ELEVENLABS_API_KEY=... python3 elevenlabs/setup.py [agent_id]
Prints the agent id to put in the ELEVENLABS_AGENT_ID variable."""
import json, os, sys, urllib.request, pathlib

API = 'https://api.elevenlabs.io'
HERE = pathlib.Path(__file__).parent
VOICE = os.environ.get('LINGOVIA_VOICE', 'OlBRrVAItyi00MuGMbna')
LLM = os.environ.get('LINGOVIA_AGENT_LLM', 'claude-haiku-5-5')
TTS = os.environ.get('LINGOVIA_TTS', 'eleven_v3_conversational')

def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Content-Type': 'application/json', 'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'proxy-injected')})
    try:
        with urllib.request.urlopen(req) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'{method} {path} -> {e.code} {e.read().decode()[:1500]}')

def s(desc, enum=None): return {'type': 'string', 'description': desc, **({'enum': enum} if enum else {})}
REACTIONS = ['smile', 'laugh', 'surprised', 'thinking', 'wink', 'nod', 'shake_head', 'wave', 'thumbs_up', 'ok', 'shrug', 'proud', 'oops']
TOOLS = [
    ('show_phrase', 'Show a phrase in the language being learned and its meaning in the learner\'s own language on their screen. Call it whenever you teach or use a phrase worth remembering.',
     {'dutch': s('The phrase in the language being learned, exactly as said.'), 'french': s('Its meaning in the learner\'s own language.')}),
    ('show_correction', 'Show a correction card on the learner\'s screen after they make a real mistake in the language they are learning.',
     {'said': s('What the learner said.'), 'correct': s('The correct sentence in the language being learned.'), 'why': s('One short sentence in the learner\'s own language explaining the mistake.')}),
    ('lesson_done', 'Record that the goal of today\'s lesson is reached. Call once, when the learner has managed the key phrases and the scene has been played. It does not end the call.',
     {'praise': s('One short sentence in the learner\'s own language about what the learner did well.')}),
    ('hang_up', 'End the call. Call it only when the learner wants to stop, says goodbye or has to go, in the same turn as your short goodbye.',
     {'reason': s('Why the call ends, in a few words.')}),
    ('react', 'Make your on-screen body react: a facial expression or a hand gesture. Call it often, the way a person reacts while talking.',
     {'reaction': s('The reaction to show.', REACTIONS)}),
]

existing = {t['tool_config']['name']: t['id'] for t in call('GET', '/v1/convai/tools').get('tools', []) if t['tool_config'].get('type') == 'client'}
tool_ids = []
for name, desc, props in TOOLS:
    cfg = {'tool_config': {'type': 'client', 'name': name, 'description': desc, 'expects_response': False,
                           'parameters': {'type': 'object', 'required': list(props), 'properties': props}}}
    if name in existing: call('PATCH', f'/v1/convai/tools/{existing[name]}', cfg); tool_ids.append(existing[name])
    else: tool_ids.append(call('POST', '/v1/convai/tools', cfg)['id'])

DV = {'day': '1', 'level': 'A0', 'lesson_title': 'Dire bonjour', 'focus': 'Les salutations', 'scenario': 'Première rencontre.',
      'phrases': '- Hallo! = Salut !', 'balance': 'Mostly French, with short Dutch phrases.', 'greeting': 'Hallo! Moi c\'est Sanne. Tu es prêt ?',
      'target_language': 'Dutch', 'native_language': 'French',
      'tutor_name': 'Sanne', 'persona': '32, a Dutch teacher from Utrecht. Warm, patient and encouraging', 'learner': 'A French speaker, complete beginner.', 'recap': ''}
agent = {
    'name': os.environ.get('LINGOVIA_AGENT_NAME', 'Lingovia - Sanne (nl-fr)'),
    'conversation_config': {
        'agent': {
            'first_message': '{{greeting}}', 'language': 'fr',
            'dynamic_variables': {'dynamic_variable_placeholders': DV},
            'prompt': {'prompt': (HERE / 'prompt.md').read_text(), 'llm': LLM, 'temperature': 0.6, 'tool_ids': tool_ids,
                       'reasoning_effort': os.environ.get('LINGOVIA_AGENT_EFFORT', 'low'), 'enable_reasoning_summary': False},
        },
        'tts': {'model_id': TTS, 'voice_id': VOICE},
        'asr': {'provider': 'scribe_realtime', 'keywords': []},
        # the learner's own language is set for each call; these are the ones a call may ask for
        'language_presets': {code: {'overrides': {}} for code in ('en', 'de', 'es', 'it', 'nl', 'pt', 'pl', 'ru', 'ja', 'ko', 'zh', 'ar', 'sv', 'no', 'da', 'fi', 'hi', 'he')},
        # patient eagerness (waits for a learner who is looking for their words) + speculative turn: answers about as fast as a person, without cutting off a learner who hesitates
        'turn': {'turn_timeout': 12, 'turn_eagerness': 'patient', 'speculative_turn': True, 'turn_model': 'turn_v3',
                 'spelling_patience': 'off', 'silence_end_call_timeout': 120},
        'conversation': {'max_duration_seconds': 1200, 'client_events': ['audio', 'interruption', 'user_transcript', 'agent_response', 'agent_response_correction', 'client_tool_call', 'vad_score']},
    },
}
# each call may pick the tutor's voice and how fast it speaks (slower for beginners)
agent['platform_settings'] = {'overrides': {'conversation_config_override': {'tts': {'voice_id': True, 'speed': True}, 'agent': {'language': True}}}}
agent_id = sys.argv[1] if len(sys.argv) > 1 else None
if agent_id: call('PATCH', f'/v1/convai/agents/{agent_id}', agent)
else: agent_id = call('POST', '/v1/convai/agents/create', agent)['agent_id']
print(agent_id)
