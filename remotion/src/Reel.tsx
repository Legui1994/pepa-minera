import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';

export type Escena = {
  tipo: 'tapa' | 'puntos' | 'fechas' | 'cierre'; cuadros: number; fondo: string; pose: string; anim?: number;
  alto: number; dx: number; foco: number; etiqueta: string; titulo: string[]; pildora?: string;
  items: {t: string; año?: string; ojo?: boolean; en: number}[]; fuente?: string;
};
export type Guion = {escenas: Escena[]};

const TINTA = '#28180f', CREMA = '#f9edd2', ORO = '#ffc327', COBRE = '#c3622d', VERDE = '#287468';
const SOMBRA = 'linear-gradient(rgba(40,24,15,.55), rgba(40,24,15,0) 55%)';
const LETRA = {fontFamily: 'Inter', fontWeight: 900, letterSpacing: '-0.02em'} as const;
const tope = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
// Entra rápido y con rebote (0,33 s), igual que en docs/movimiento-y-sonido.md
const pone = (f: number, en: number) => interpolate(f, [en, en + 8], [0, 1], {...tope, easing: Easing.out(Easing.back(1.7))});
const borde = (n: number): React.CSSProperties => ({WebkitTextStroke: `${n}px ${TINTA}`, paintOrder: 'stroke fill'});

// Un número grande del título sube contando; los años no.
const cuenta = (t: string, f: number) => t.replace(/\d[\d.]*/g, (n) => {
  const v = Number(n.replace(/\./g, ''));
  if (v < 50 || (v > 1900 && v < 2100)) return n;
  return Math.round(v * interpolate(f, [6, 26], [0, 1], {...tope, easing: Easing.out(Easing.cubic)})).toLocaleString('es-AR');
});

const Pepa: React.FC<{e: Escena}> = ({e}) => {
  const f = useCurrentFrame();
  const llega = pone(f, 0), pulso = Math.sin((f / 24) * Math.PI * 2);   // respira una vez cada 2 pulsos
  const src = e.anim ? `anim/${e.pose}/${String(f % e.anim).padStart(2, '0')}.png` : `pose/${e.pose}.png`;
  return (
    <div style={{position: 'absolute', left: 0, width: 1080, bottom: 300, height: e.alto, display: 'flex', justifyContent: 'center',
      transformOrigin: '50% 100%', translate: `${e.dx}px ${(1 - llega) * 260}px`,
      transform: e.anim ? undefined : `scale(${1 - pulso * 0.008}, ${1 + pulso * 0.014}) rotate(${Math.sin((f / 48) * Math.PI * 2) * 0.9}deg)`,
      filter: 'drop-shadow(0 14px 12px rgba(40,24,15,.35))'}}>
      <Img src={staticFile(src)} style={{height: e.alto, flexShrink: 0}} />
    </div>
  );
};

const Titulo: React.FC<{e: Escena}> = ({e}) => {
  const f = useCurrentFrame(), largo = Math.max(...e.titulo.map((t) => t.replace(/\*/g, '').length));
  const cuerpo = Math.min(e.tipo === 'tapa' ? 162 : 104, 1560 / largo);
  return (
    <div style={{...LETRA, fontSize: cuerpo, lineHeight: 1.08}}>
      {e.titulo.map((t, i) => {
        const k = pone(f, 2 + i * 4), oro = t.startsWith('*');
        return <div key={i} style={{color: oro ? ORO : CREMA, ...borde(18), scale: String(k), transformOrigin: '0 60%', opacity: k > 0 ? 1 : 0, whiteSpace: 'nowrap'}}>{cuenta(t.replace(/\*/g, ''), f)}</div>;
      })}
    </div>
  );
};

const Escenario: React.FC<{e: Escena}> = ({e}) => {
  const f = useCurrentFrame(), avance = f / e.cuadros;
  const iris = interpolate(f, [0, 11], [0, 1500], {...tope, easing: Easing.out(Easing.cubic)});
  const sale = interpolate(f, [e.cuadros - 4, e.cuadros], [0, 1], {...tope, easing: Easing.in(Easing.cubic)});
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{clipPath: `circle(${iris}px at 540px 1150px)`}}>
        <Img src={staticFile(`fondo/${e.fondo}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${e.foco + avance * 8}% 50%`, scale: String(1.02 + avance * 0.04)}} />
        <AbsoluteFill style={{background: SOMBRA}} />
      </AbsoluteFill>
      <Pepa e={e} />
      <div style={{position: 'absolute', left: 70, right: 130, top: 235, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 26, opacity: 1 - sale, translate: `0 ${-sale * 60}px`}}>
        <div style={{...LETRA, letterSpacing: 0, fontSize: 36, color: CREMA, background: COBRE, border: `6px solid ${TINTA}`, borderRadius: 20, padding: '10px 24px', scale: String(pone(f, 0)), transformOrigin: '0 50%'}}>{e.etiqueta}</div>
        <Titulo e={e} />
        {e.pildora ? <div style={{...LETRA, letterSpacing: 0, fontSize: 50, color: TINTA, background: ORO, border: `7px solid ${TINTA}`, borderRadius: 60, padding: '12px 34px', scale: String(pone(f, 14)), transformOrigin: '0 50%'}}>{e.pildora}</div> : null}
        {e.items.map((it, i) => {
          const k = pone(f, it.en);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, maxWidth: 880, background: CREMA, border: `6px solid ${TINTA}`, borderRadius: 26, padding: '18px 28px', boxShadow: `0 9px 0 ${TINTA}`,
              scale: String(k), rotate: `${(1 - k) * -5}deg`, transformOrigin: '0 50%'}}>
              {it.año ? <div style={{...LETRA, letterSpacing: 0, fontSize: 34, whiteSpace: 'nowrap', color: CREMA, background: it.ojo ? COBRE : VERDE, borderRadius: 14, padding: '8px 16px'}}>{it.año}</div>
                : <div style={{width: 26, height: 26, flexShrink: 0, rotate: '45deg', borderRadius: 5, background: it.ojo ? COBRE : ORO, border: `5px solid ${TINTA}`}} />}
              <div style={{fontFamily: 'Inter', fontWeight: 800, fontSize: 45, lineHeight: 1.16, color: TINTA}}>{it.t}</div>
            </div>
          );
        })}
        {e.fuente ? <div style={{fontFamily: 'Inter', fontWeight: 700, fontSize: 27, color: CREMA, ...borde(8), opacity: pone(f, 8)}}>{e.fuente}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

export const Reel: React.FC<Guion> = ({escenas}) => {
  let t = 0;
  return (
    <AbsoluteFill style={{background: TINTA}}>
      {escenas.map((e, i) => {
        const desde = t; t += e.cuadros;
        const antes = escenas[i - 1];
        return (
          <React.Fragment key={i}>
            {antes ? <Sequence from={desde} durationInFrames={11}><AbsoluteFill><Img src={staticFile(`fondo/${antes.fondo}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${antes.foco + 8}% 50%`, scale: '1.06'}} /><AbsoluteFill style={{background: SOMBRA}} /></AbsoluteFill></Sequence> : null}
            <Sequence from={desde} durationInFrames={e.cuadros}><Escenario e={e} /></Sequence>
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
