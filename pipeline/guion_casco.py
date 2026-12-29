import math, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R='/home/user/pepa-minera/'; sys.path.insert(0,R+'pipeline'); import carousel as K
CI=Image.open(R+'assets/backgrounds/calle_viento_cielo.png').convert('RGBA'); CA=Image.open(R+'assets/backgrounds/calle_viento.png').convert('RGBA'); INK=(54,34,20); W,H=1080,1920
f=lambda k:ImageFont.truetype(K.FONTDIR+'Inter-Black.otf',k)
def fondo(x,y,z):  # centro x, base y, zoom
    z=max(z*1.1,1.09); y=min(1920,max(y,H/z+2)); w,h=W/z,H/z; o=Image.new('RGBA',(W,H)); 
    for im,px in ((CI,.6),(CA,1.)): cx=1620+(x-1620)*px; b=(cx-w/2,y-h,cx+w/2,y); o.alpha_composite(im.crop(tuple(map(round,b))).resize((W,H),Image.LANCZOS))
    return o
def poner(o,n,x,pie,u,somb=1,y=0):  # u: px por unidad; pie: linea del piso
    a=Image.open(f'liso_{n}.png').convert('RGBA'); k=u/(1650/7.3); a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); base=(3.1+7.3/2)*u
    if somb: Z=Image.new('RGBA',(W,H)); ImageDraw.Draw(Z).ellipse([x-1.25*u*somb,pie-.16*u,x+1.45*u*somb,pie+.2*u],fill=(48,28,22,105)); o.alpha_composite(Z.filter(ImageFilter.GaussianBlur(7)))
    t=Image.new('RGBA',(W,H)); t.paste(a,(round(x-a.width/2),round(pie-base-y*u))); o.alpha_composite(t)
def casco(o,n,x,y,u):
    a=Image.open(f'liso_{n}.png').convert('RGBA'); a=a.crop(a.getbbox()); k=u*2.3/a.width; a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); t=Image.new('RGBA',(W,H)); t.paste(a,(round(x-a.width/2),round(y-a.height/2))); o.alpha_composite(t)
CARA=[540,1120]
def viento(o,L,s,n=26,zona=(300,1700)):
    g=2; Z=Image.new('RGBA',(W*g,H*g)); d=ImageDraw.Draw(Z); r=random.Random(s)
    for x,y,l,q in L:
        P=[(x+l*i/24,y+11*math.sin(i/3.4)) for i in range(25)]; X,Y=P[-1]; P+=[(X+q*(1-a/430)*math.sin(math.radians(a)),Y-q+q*(1-a/430)*math.cos(math.radians(a))) for a in range(0,310,10)]
        for c,w in ((INK,20),((255,244,218),11)):
            d.line([(a*g,b*g) for a,b in P],fill=c,width=w*g,joint='curve'); [d.ellipse([a*g-w*g/2,b*g-w*g/2,a*g+w*g/2,b*g+w*g/2],fill=c) for a,b in (P[0],P[-1])]
    for _ in range(n):
        x,y,a,k=r.uniform(0,W),r.uniform(*zona),r.uniform(-.9,.5),r.uniform(16,27)
        if abs(x-CARA[0])<330 and abs(y-CARA[1])<440: continue
        u,v=math.cos(a)*k,math.sin(a)*k; P=[(x-u,y-v),(x-.1*u+.5*v,y-.1*v-.5*u),(x+u,y+v),(x-.1*u-.5*v,y-.1*v+.5*u)]; c=r.choice(((214,130,52),(134,150,62),(190,96,48),(98,142,66))); d.polygon([(p*g,q*g) for p,q in P],fill=c); d.line([(p*g,q*g) for p,q in P+P[:1]],fill=INK,width=5*g,joint='curve'); d.line([(P[0][0]*g,P[0][1]*g),(P[2][0]*g,P[2][1]*g)],fill=INK,width=3*g)
    o.alpha_composite(Z.resize((W,H),Image.LANCZOS))
def polvo(o,C):
    Z=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(Z)
    for x,y,r in C: d.ellipse([x-r-5,y-r*.8-5,x+r+5,y+r*.8+5],fill=INK)
    for x,y,r in C: d.ellipse([x-r,y-r*.8,x+r,y+r*.8],fill=(238,212,168))
    o.alpha_composite(Z)
def cartel(o,y,L,ancho=880):
    h=sum(k*1.24 for _,k,_ in L)+56; d=ImageDraw.Draw(o); x=(W-ancho)/2; d.rounded_rectangle([x+10,y+12,x+ancho+10,y+h+12],34,fill=(54,34,20,150)); d.rounded_rectangle([x,y,x+ancho,y+h],34,fill=(252,238,206),outline=INK,width=9); yy=y+28
    for t,k,c in L: d.text((W/2,yy+k*.62),t,font=f(k),fill=c,anchor='mm'); yy+=k*1.24
RO,TE=(196,52,42),(28,116,110); E=[]
o=fondo(1240,1770,1.0); viento(o,[(40,700,230,34)],1); CARA[0]=500; poner(o,'aguanta',500,1540,165); viento(o,[(60,1330,170,28),(700,880,200,30)],2,14); E.append((o,'1. «¡Hola, felices fiestas! ¡Uy, qué viento!»','Se agarra el casco con una mano y hace equilibrio'))
o=fondo(1330,1800,1.0); viento(o,[(60,620,220,32)],3); CARA[0]=470; poner(o,'vuela',470,1560,165); viento(o,[(640,1150,240,34)],4,20); E.append((o,'2. «¡Mi casco!»','Una ráfaga se lo lleva entero, girando'))
o=fondo(1900,1800,.96); viento(o,[(90,980,190,30)],5); CARA[0]=420; poner(o,'corre0',400,1560,150); casco(o,'-30_20_-30',850,820,150); polvo(o,[(120,1530,50),(60,1550,34),(185,1556,32),(95,1490,28)]); viento(o,[(560,900,130,24)],6,24); cartel(o,250,[('MIÉRCOLES 30',58,TE),('Viento sur',92,RO),('Puede superar los 90 km/h',52,INK)]); E.append((o,'3. Lo persigue y da la noticia','El dato aparece mientras corre'))
o=fondo(1560,1770,1.02); poner(o,'toca',540,1560,165); viento(o,[(40,1000,170,28),(820,1330,150,26)],7,22); cartel(o,250,[('Antes de que llegue',58,TE),('Entrá macetas y sillas',54,INK),('Descolgá la ropa',54,INK),('Cargá el celular',54,INK)]); E.append((o,'4. Pregunta: «¿Y vos, ya guardaste todo?»','Los consejos entran de a uno'))
o=fondo(2560,1800,1.0); CARA[0]=450; poner(o,'salta',420,1570,150,.7); casco(o,'20_-30_25',800,560,150); viento(o,[(60,760,190,30),(700,1300,190,30)],8,24); E.append((o,'5. ¡Salta para atraparlo!','Primer intento: casi, casi…'))
o=fondo(2560,1780,1.0); poner(o,'avisa',520,1560,170); viento(o,[(60,640,200,30)],9,16); cartel(o,260,[('¡Ahora sí, con barbijo!',64,RO)],900); E.append((o,'6. El final: ¡lo ató!','«¿Y a vos, qué se te voló? Contame»'))
w,h,p,tx=600,1067,26,118; bo=Image.new('RGB',(3*w+4*p,2*(h+tx)+3*p+96),(250,236,206)); d=ImageDraw.Draw(bo); d.text((bo.width/2,62),'«¡SE ME VOLÓ EL CASCO!»  ·  Guion en dibujos',font=f(50),fill=RO,anchor='mm')
for i,(o,a,b) in enumerate(E):
    o.convert('RGB').save(f'esc{i+1}.png'); x,y=p+i%3*(w+p),110+i//3*(h+tx+p); bo.paste(o.convert('RGB').resize((w,h),Image.LANCZOS),(x,y)); d.rectangle([x,y,x+w,y+h],outline=INK,width=6); d.text((x+4,y+h+36),a,font=f(24),fill=INK,anchor='lm'); d.text((x+4,y+h+74),b,font=ImageFont.truetype(K.FONTDIR+'Inter-Bold.otf',22),fill=(110,80,56),anchor='lm')
bo.save('guion.png')

# laminas de personaje y de casco
AZ=(150,190,200)
import glob; A_={q[:-4]:Image.open(q).width for q in glob.glob('*_*.png')}
def hoja(sal,tit,F,n,cw,ch,caja):
    r=-(-len(F)//n); im=Image.new('RGB',(n*cw+60,r*(ch+56)+130),AZ); d=ImageDraw.Draw(im); d.text((im.width/2,66),tit,font=f(50),fill=INK,anchor='mm')
    for i,(q,t) in enumerate(F):
        a=Image.open(f'{q}.png').convert('RGBA'); bb=a.getbbox(); a=a.crop(bb); k=caja*(700 if q.startswith(('liso_f','liso_s','liso_t','rulo')) else 1170)/A_[q]; a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); x,y=30+i%n*cw,120+i//n*(ch+56); im.paste(a,(x+(cw-a.width)//2,y+(ch-a.height if caja>.7 else (ch-a.height)//2)),a); d.text((x+cw/2,y+ch+22),t,font=f(28),fill=INK,anchor='mm')
    im.save(sal)
hoja('cabeza.png','PEPITA: LA CABEZA SIN CASCO',[('liso_frente','Con casco'),('liso_sin_frente','A · Lisa'),('rulo_sin_frente','B · Con rulito'),('liso_tres','Con casco'),('liso_sin_tres','A · Lisa'),('rulo_sin_tres','B · Con rulito')],3,640,640,.92)
hoja('casco.png','EL CASCO: ENTERO DESDE TODOS LADOS',[('liso_0_0_0','De frente'),('liso_-10_35_0','De costado'),('liso_60_-20_20','De arriba'),('liso_-35_10_-25','Volando'),('liso_-70_20_0','Por dentro'),('liso_150_30_10','Dado vuelta')],3,640,560,.56)
