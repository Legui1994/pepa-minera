"""Voces fijas de la familia de Pepa, sin créditos. Cada personaje tiene SIEMPRE la misma voz: parte de una muestra
propia (assets/voces/NOMBRE.wav + .txt), diseñada por nosotros con Qwen3-TTS (Apache 2.0). Pepa no está acá: su voz es la de ElevenLabs.

Uso: HF_HUB_DISABLE_XET=1 q/bin/python pipeline/voz_familia.py dialogo.json carpeta/ [semillas=1,2]
dialogo.json: [["tito", "¡Hola!"], ["pepita", "¡Hola, Tito!"]] → carpeta/00_tito_1.wav, ...
"""
import json, os, sys, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/voces')
L = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.bfloat16)
P = {n: m.create_voice_clone_prompt(ref_audio=f'{R}/{n}.wav', ref_text=open(f'{R}/{n}.txt').read()) for n in {x[0] for x in L}}
for s in (sys.argv[3] if len(sys.argv) > 3 else '1').split(','):
    for i, (n, t) in enumerate(L):
        torch.manual_seed(int(s)); w, sr = m.generate_voice_clone(text=t, language='Spanish', voice_clone_prompt=P[n])
        sf.write(f'{out}/{i:02d}_{n}_{s}.wav', w[0], sr); print(i, n, s, round(len(w[0]) / sr, 1), flush=True)
