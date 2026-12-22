"""Une las tomas elegidas de un diálogo en una sola pista, con pausas naturales y volumen parejo.
Uso: python3 pipeline/unir_dialogo.py dialogo.json carpeta_tomas/ ID 1,2,1,3,...
Deja audio/ID.wav, audio/ID.txt y build/ID_turnos.json (quién habla y cuándo)."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_reel as AR
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; SR = 44100
L = json.load(open(sys.argv[1])); D, ID = sys.argv[2:4]; tomas = sys.argv[4].split(','); out = [np.zeros(int(.08 * SR))]; T = []; t = .08
for i, ((n, tx), k) in enumerate(zip(L, tomas)):
    y = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{D}/{i:02d}_{n}_{k}.wav', '-af', 'highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32)
    e = np.convolve(np.abs(y), np.ones(882) / 882, 'same'); on = np.where(e > e.max() * .03)[0]; y = y[max(0, on[0] - 1300):on[-1] + 3500].copy()   # saca silencios de las puntas
    v = y[np.abs(y) > np.abs(y).max() * .05]; y *= .15 / np.sqrt((v ** 2).mean()); y[:220] *= np.linspace(0, 1, 220); y[-1300:] *= np.linspace(1, 0, 1300)
    T.append(dict(quien=n, start=round(t, 3), end=round(t + len(y) / SR, 3), texto=tx)); g = np.zeros(int(.20 * SR)); out += [y, g]; t += (len(y) + len(g)) / SR
x = np.concatenate(out); x = np.tanh(x / max(.95, np.abs(x).max()) * 1.1) * .86; AR.guardar_wav(f'{R}build/_{ID}.wav', np.stack([x, x], 1))
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', f'{R}build/_{ID}.wav', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=8', '-ac', '1', '-ar', '44100', f'{R}audio/{ID}.wav'])
open(f'{R}audio/{ID}.txt', 'w').write(' '.join(x[1] for x in L) + '\n'); json.dump(T, open(f'{R}build/{ID}_turnos.json', 'w'), ensure_ascii=False, indent=1)
for x in T: print(x['quien'], x['start'], x['end'])
