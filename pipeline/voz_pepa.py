"""Voz de Pepa sin créditos: Qwen3-TTS VoiceDesign (Apache 2.0), corre sin placa de video (unos 4 s por segundo de audio).
La voz se diseña describiéndola; no copia la de ElevenLabs. Cada semilla da una toma distinta: conviene generar 3 y elegir.

Instalar: python3 -m venv q && q/bin/pip install qwen-tts faster-whisper
Uso:      HF_HUB_DISABLE_XET=1 q/bin/python pipeline/voz_pepa.py guion.txt salida.wav [semilla=13]
"""
import sys, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
PEPA = ("Locutora argentina joven, voz aguda de caricatura, alegre y pícara, acento porteño muy marcado, "
        "entonación cantada, yeísmo rehilado (sh), publicidad de radio con mucha energía.")
torch.manual_seed(int(sys.argv[3]) if len(sys.argv) > 3 else 13)
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map='cpu', dtype=torch.bfloat16)
w, sr = m.generate_voice_design(text=open(sys.argv[1]).read().strip(), language='Spanish', instruct=PEPA)
sf.write(sys.argv[2], w[0], sr)
