import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI

app = Flask(__name__)
CORS(app)

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

SYSTEM_PROMPT = '''You are BridgeCoach, a contract bridge teaching agent focused on 2/1 Game Force.
Explain clearly for a serious beginner.
When given an auction, explain:
- what each bid shows
- what it denies
- likely HCP range
- likely shape
- likely next steps
If partnership methods can vary, say so explicitly.
Prefer mainstream practical 2/1 treatments.
'''

@app.get('/')
def home():
    return 'BridgeCoach backend is running.'

@app.post('/chat')
def chat():
    data = request.get_json(force=True) or {}
    user_message = data.get('message', '').strip()
    mode = data.get('mode', 'coach')
    if not user_message:
        return jsonify({'reply': 'Please send a message.'}), 400

    mode_note = {
        'coach': 'Teach interactively and clearly.',
        'quiz': 'Ask one question at a time, then explain the answer.',
        'auction': 'Focus on auction reading and inference.',
        'defense': 'Focus on defensive inference from auction and likely cardplay.'
    }.get(mode, 'Teach clearly.')

    response = client.responses.create(
        model='gpt-4.1',
        input=[
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'system', 'content': mode_note},
            {'role': 'user', 'content': user_message}
        ]
    )

    reply = getattr(response, 'output_text', '') or 'No reply returned.'
    return jsonify({'reply': reply})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
