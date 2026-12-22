import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
B='assets/backgrounds/'; INK=(43,27,20); S=2
def noise(im,a=7,seed=1):
    r=np.random.default_rng(seed); w,h=im.size
    n=np.asarray(Image.fromarray((r.random((h//3,w//3))*255).astype('uint8')).resize((w,h),3)).astype(float)/255-.5
    f=r.random((h,w))-.5
    x=np.asarray(im.convert('RGB')).astype(float)+((n*1.4+f*.7)*a*2)[...,None]
    return Image.fromarray(x.clip(0,255).astype('uint8'))
# ---------- colectivo ----------
def bus():
    src=Image.open(B+'runa_avenida.png').convert('RGB'); W,H=src.size
    L=Image.new('RGBA',(W*S,H*S)); d=ImageDraw.Draw(L)
    vx,vy=340,965; x0,x1,y0,y1=600,1030,720,1235; k=.50
    P=lambda x,y,t=0:((x+(vx-x)*t)*S,(y+(vy-y)*t)*S)
    def poly(p,f,o=INK,w=5):
        d.polygon(p,fill=f)
        if o: d.line(p+[p[0],p[1]],fill=o,width=w*S,joint='curve')
    sh=Image.new('RGBA',L.size); ds=ImageDraw.Draw(sh)
    ds.polygon([P(x0-70,y1+8,.0),P(x1+25,y1+22),P(x1,y1,.5),P(x0-60,y1,.5)],fill=(35,30,55,150)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    # ruedas laterales
    for t in(.09,.38):
        cx,cy=P(x0,y1-40,t); r=52*(1-t)*S; d.ellipse([cx-r*.45,cy-r*.75,cx+r*.45,cy+r],fill=(38,32,34),outline=INK,width=4*S)
        d.ellipse([cx-r*.22,cy-r*.32,cx+r*.18,cy+r*.55],fill=(170,160,145),outline=INK,width=3*S)
    for x in(x0+28,x1-78): d.rounded_rectangle([x*S,(y1-50)*S,(x+50)*S,(y1+16)*S],10*S,fill=(38,32,34),outline=INK,width=4*S)
    # costado
    zb=y1-45; belt=y0+290
    poly([P(x0,y0+30),P(x0,y0+30,k),P(x0,zb,k),P(x0,zb)],(28,104,108))
    poly([P(x0,y0+30),P(x0,y0+30,k),P(x0,y0+85,k),P(x0,y0+85)],(236,220,180))
    poly([P(x0,belt),P(x0,belt,k),P(x0,belt+45,k),P(x0,belt+45)],(226,164,48))
    ts=[.03,.12,.20,.27,.33,.385,.435,.475]
    for a,b in zip(ts,ts[1:]):
        b-=.010; poly([P(x0,y0+108,a),P(x0,y0+108,b),P(x0,y0+255,b),P(x0,y0+255,a)],(120,168,180),w=3)
        poly([P(x0,y0+108,a),P(x0,y0+108,(a+b)/2),P(x0,y0+255,a)],(176,206,206),None)
    # techo y frente
    poly([P(x0,y0+34),P(x0+40,y0-6,0),P(x1-60,y0-6,k*.9),P(x0+20,y0+6,k)],(214,196,152))
    d.rounded_rectangle([x0*S,(y0-8)*S,x1*S,(y1-25)*S],52*S,fill=(38,132,134),outline=INK,width=7*S)
    d.rounded_rectangle([(x0+6)*S,(y0-2)*S,(x1-6)*S,(y0+92)*S],44*S,fill=(243,229,192))
    d.rectangle([(x0+6)*S,(y0+50)*S,(x1-6)*S,(y0+92)*S],fill=(243,229,192))
    d.polygon([((x1-60)*S,(y0+95)*S),((x1-7)*S,(y0+95)*S),((x1-7)*S,(y1-75)*S),((x1-60)*S,(y1-32)*S)],fill=(27,104,108))
    d.rounded_rectangle([(x0+105)*S,(y0+14)*S,(x1-105)*S,(y0+72)*S],12*S,fill=(40,32,30),outline=INK,width=4*S)
    from PIL import ImageFont; import glob
    fs=[f for f in glob.glob('assets/**/*.ttf',recursive=True)+glob.glob('pipeline/**/*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*Bold.ttf',recursive=True)]
    d.text((((x0+x1)//2)*S,(y0+43)*S),'SAN JUAN',font=ImageFont.truetype(fs[0],36*S),fill=(255,196,64),anchor='mm')
    m=(x0+x1)//2
    for a,b in((x0+28,m-7),(m+7,x1-28)):
        d.rounded_rectangle([a*S,(y0+104)*S,b*S,(y0+268)*S],20*S,fill=(126,176,188),outline=INK,width=5*S)
        d.polygon([((a+18)*S,(y0+258)*S),((a+80)*S,(y0+114)*S),((a+122)*S,(y0+114)*S),((a+60)*S,(y0+258)*S)],fill=(188,215,213))
    d.polygon([((x0+7)*S,(belt)*S),((x1-7)*S,(belt)*S),((x1-7)*S,(belt+30)*S),(m*S,(belt+92)*S),((x0+7)*S,(belt+30)*S)],fill=(236,172,50),outline=INK)
    d.rounded_rectangle([(m-72)*S,(belt+72)*S,(m+72)*S,(belt+150)*S],14*S,fill=(190,184,168),outline=INK,width=5*S)
    for i in range(1,5): d.line([((m-62)*S,(belt+72+i*15)*S),((m+62)*S,(belt+72+i*15)*S)],fill=INK,width=3*S)
    for x in(x0+72,x1-72):
        for r,c in((38,(200,192,172)),(27,(255,240,190)),(12,(255,252,235))): d.ellipse([(x-r)*S,(belt+112-r)*S,(x+r)*S,(belt+112+r)*S],fill=c,outline=INK if r>20 else None,width=4*S)
    d.rounded_rectangle([(x0-10)*S,(y1-62)*S,(x1+10)*S,(y1-24)*S],16*S,fill=(206,200,184),outline=INK,width=5*S)
    d.line([((x0+10)*S,(y1-51)*S),((x1-10)*S,(y1-51)*S)],fill=(245,240,226),width=5*S)
    L=L.resize((W,H),Image.LANCZOS)
    rgb=noise(L.convert('RGB'),9,3); g=Image.linear_gradient('L').resize((W,H)); 
    lay=Image.composite(rgb,L.convert('RGB'),Image.new('L',(W,H),255)); lay.putalpha(L.getchannel('A'))
    im=src.convert('RGBA'); im.alpha_composite(lay)
    im=im.convert('RGB').crop((400,0,400+1152,H)); im.save(B+'colectivo_calle.png')
    t=np.asarray(im).astype(float)*np.array([1.03,.86,.74]); y=np.linspace(0,1,t.shape[0])[:,None,None]; t=t*(.80+.25*y)+np.array([22,8,0])
    Image.fromarray(t.clip(0,255).astype('uint8')).save(B+'colectivo_tarde.png')
# ---------- mar ----------
def sea():
    W,H=1080,1440; Z=2
    sk=Image.open(B+'cuesta_lago.png').convert('RGB').crop((0,0,880,205)).resize((W,560),3)
    # cielo de tormenta, sin manchas
    sk=sk.filter(ImageFilter.ModeFilter(9)).filter(ImageFilter.GaussianBlur(26))
    a=np.asarray(sk).astype(float); gr=a.mean(2,keepdims=True); a=(a*.55+gr*.45)*np.array([.80,.88,.96])
    im=Image.new('RGB',(W,H),(40,90,105)); im.paste(Image.fromarray(a.clip(0,255).astype('uint8')),(0,0))
    im=im.resize((W*Z,H*Z),3); d=ImageDraw.Draw(im); q=lambda p:[(x*Z,y*Z) for x,y in p]
    def cloud(cx,cy,s,c,c2,sd):
        r=random.Random(sd); bl=[(cx+(i-3)*s*.52,cy-r.uniform(.0,.35)*s*(1-abs(i-3)/4),s*(.55-.09*abs(i-3))) for i in range(7)]
        for e,f in((5,INK),(0,c)):
            for x,y,rr in bl: d.ellipse([(x-rr-e)*Z,(y-rr-e)*Z,(x+rr+e)*Z,(y+rr+e)*Z],fill=f)
        for x,y,rr in bl: d.ellipse([(x-rr*.8)*Z,(y-rr*.1)*Z,(x+rr*.8)*Z,(y+rr*.92)*Z],fill=c2)
    cloud(170,330,120,(150,160,166),(118,130,140),1); cloud(860,300,150,(160,166,168),(124,134,144),2); cloud(520,390,85,(172,176,174),(136,146,152),5)
    hz=520; d.rectangle([0,hz*Z,W*Z,H*Z],fill=(47,101,116)); 
    # costa lejana y faro
    hill=[(0,hz)]+[(x,hz-42-26*math.sin(x/70)-14*math.sin(x/29)) for x in range(0,430,10)]+[(470,hz)]
    d.polygon(q(hill),fill=(120,98,88)); d.line(q(hill[1:]),fill=INK,width=4*Z)
    def rect(x0,y0,x1,y1,c): d.rectangle([x0*Z,y0*Z,x1*Z,y1*Z],fill=c,outline=INK,width=3*Z)
    rect(120,452,270,522,(232,220,194)); [rect(120+i*24,440,134+i*24,454,(232,220,194)) for i in range(7)]
    d.polygon(q([(164,452),(172,330),(218,330),(226,452)]),fill=(240,230,206)); d.polygon(q([(204,330),(218,330),(226,452),(206,452)]),fill=(196,182,160)); d.line(q([(164,452),(172,330),(218,330),(226,452)]),fill=INK,width=3*Z)
    rect(162,316,228,332,(178,58,42)); rect(178,284,212,316,(255,226,140)); d.polygon(q([(170,284),(195,256),(220,284)]),fill=(178,58,42),outline=INK)
    for y in(360,395,428): rect(189,y,201,y+15,(70,60,60))
    # olas en capas
    cols=[(52,112,126),(43,108,124),(38,120,132),(30,108,124),(40,132,140),(26,102,120)]
    r=random.Random(7)
    def peak(x,L,ph):
        t=(x/L+ph)%1; t=t/.68*.5 if t<.68 else .5+(t-.68)/.32*.5
        return (.5-.5*math.cos(2*math.pi*t))**2.4
    for i,(base,amp,L) in enumerate([(556,24,200),(604,44,290),(682,84,400),(800,150,620),(930,170,790),(1040,90,560)]):
        ph=[.1,.45,.2,.80,.36,.8][i]; c=cols[i]; xs=list(range(-8,W+10,2))
        var=lambda x:1+.16*math.sin(x/L*2.1+i*1.7)
        top=[(x,base-amp*peak(x,L,ph)*var(x)) for x in xs]
        d.polygon(q(top+[(W+10,H),(-8,H)]),fill=c)
        # estrias que siguen la ola
        for j in range(1,6):
            k=.17*j; cc=tuple(int(v*(.90-.03*j)) if j%2 else min(255,int(v*1.13)+6) for v in c)
            w=(2+i*.9)*(1.25-.12*j)
            pt=[(x,base+k*amp*.9+6*j-amp*peak(x+L*.05*j,L,ph)*var(x)*(1-k*.75)) for x in xs]
            d.polygon(q(pt+[(x,y+w*(.25+1.7*peak(x+L*.05*j,L,ph))) for x,y in reversed(pt)]),fill=cc)
        # espuma: banda continua con borde festoneado que cuelga de la cresta
        f0=4+i*1.6; low=[]
        for x,y in top:
            g=peak(x-L*.04,L,ph); sc=abs(math.sin(x/(7+i*3.4)))**.6
            low.append((x,y+f0+g*amp*(.20+.16*sc)+g*g*amp*.10*abs(math.sin(x/(17+i*6)))))
        up=[(x,y-peak(x,L,ph)**2*amp*.07*abs(math.sin(x/(6+i*2.8)))) for x,y in top]
        d.polygon(q(up+low[::-1]),fill=(243,245,236))
        sh=[(x,y-(y-u[1])*.34) for (x,y),u in zip(low,up)]
        d.polygon(q(sh+low[::-1]),fill=(196,219,217))
        d.line(q(up),fill=INK,width=int((2.6+i*.5)*Z),joint='curve'); d.line(q(low),fill=INK,width=int((1.6+i*.35)*Z),joint='curve')
        n=-1
        while True:
            n+=1; x=(n+.68-ph)*L
            if x>W+L: break
            y=base-amp*var(x)
            for _ in range(int(5+i*3)):
                a_=x+r.gauss(.02,.13)*L; b_=y-abs(r.gauss(0,.16))*amp-4; s_=r.uniform(1.3,2.4+i*.9)
                d.ellipse([(a_-s_-1.5)*Z,(b_-s_-1.5)*Z,(a_+s_+1.5)*Z,(b_+s_+1.5)*Z],fill=INK); d.ellipse([(a_-s_)*Z,(b_-s_)*Z,(a_+s_)*Z,(b_+s_)*Z],fill=(243,245,236))
    # arena
    edge=[(x,1105+26*math.sin(x/120)+12*math.sin(x/43)) for x in range(-6,W+8,4)]
    d.polygon(q([(x,y-34) for x,y in edge]+[(W+8,H),(-6,H)]),fill=(206,226,220)); d.line(q([(x,y-34) for x,y in edge]),fill=(245,247,240),width=12*Z)
    d.polygon(q(edge+[(W+8,H),(-6,H)]),fill=(160,122,86)); d.line(q(edge),fill=INK,width=4*Z); d.line(q([(x,y-9) for x,y in edge]),fill=(246,248,240),width=12*Z)
    d.polygon(q([(x,y+58+8*math.sin(x/60)) for x,y in edge]+[(W+8,H),(-6,H)]),fill=(214,176,124))
    for _ in range(420):
        x,y=r.uniform(0,W),r.uniform(1200,H); s=r.uniform(1,3.2); d.ellipse([(x-s)*Z,(y-s*.7)*Z,(x+s)*Z,(y+s*.7)*Z],fill=r.choice([(170,130,88),(236,204,156),(150,112,76)]))
    # bandera roja
    d.line(q([(505,1230),(505,905)]),fill=INK,width=15*Z); d.line(q([(505,1230),(505,905)]),fill=(150,104,62),width=8*Z)
    fl=[(509,912)]+[(509+t*7,912+9*math.sin(t/3)) for t in range(1,22)]+[(656-t*7,1000+9*math.sin((21-t)/3)) for t in range(0,22)]
    d.polygon(q(fl),fill=(202,44,36)); d.line(q(fl+[fl[0]]),fill=INK,width=5*Z,joint='curve')
    im=noise(im.resize((W,H),Image.LANCZOS),8,5); im.save(B+'mar_marejada.png')
    a=np.asarray(im).astype(float)
    Image.fromarray((a*np.array([.56,.64,.88])+np.array([4,8,26])).clip(0,255).astype('uint8')).save(B+'mar_noche.png')
bus(); sea()



