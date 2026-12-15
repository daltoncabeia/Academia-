import re,sys
from PIL import Image
D='/home/user/Academia-/video-v2/'
src=open(D+'index.html').read()
R={}
def r(n):
    if n not in R:
        w,h=Image.open(f'{D}img/{n}.jpg').size;R[n]=w/h
    return R[n]
GAP=36
def single(ims,A):
    x,y,W,H=A;h=H;w=h*r(ims[0])
    if w>W:w=W;h=w/r(ims[0])
    return [(ims[0],x+(W-w)/2,y+(H-h)/2,w,h)]
def duo(ims,A):
    x,y,W,H=A;st=70
    w=(W-GAP)/2;hs=[w/r(n) for n in ims]
    if max(hs)+st>H:
        k=(H-st)/max(hs);w*=k;hs=[h*k for h in hs]
    tot=2*w+GAP;x0=x+(W-tot)/2;y0=y+(H-max(hs)-st)/2
    return [(ims[0],x0,y0,w,hs[0]),(ims[1],x0+w+GAP,y0+st,w,hs[1])]
def collage(ims,A):
    x,y,W,H=A;r1,r2,r3=map(r,ims);s=1/r2+1/r3
    Hh=(W-GAP+GAP/s)/(r1+1/s);Hh=min(Hh,H)
    c=(Hh-GAP)/s;w1=Hh*r1;tot=w1+GAP+c
    x0=x+(W-tot)/2;y0=y+(H-Hh)/2
    return [(ims[0],x0,y0,w1,Hh),(ims[1],x0+w1+GAP,y0,c,c/r2),(ims[2],x0+w1+GAP,y0+c/r2+GAP,c,c/r3)]
def collageR(ims,A):
    out=collage([ims[1],ims[2],ims[0]] if False else ims,A)
    x,y,W,H=A;cx=x+W/2
    return [(n,2*cx-(px+w),py,w,h) for n,px,py,w,h in out]
def row(ims,A):
    x,y,W,H=A;w=(W-2*GAP)/3;hs=[w/r(n) for n in ims];hm=max(hs)
    y0=y+(H-hm)/2
    return [(n,x+k*(w+GAP),y0+(hm-hs[k])/2,w,hs[k]) for k,n in enumerate(ims)]
def grid(ims,A):
    x,y,W,H=A;rr=sum(map(r,ims))/4
    w=(W-GAP)/2;h=w/rr
    if 2*h+GAP>H:h=(H-GAP)/2;w=h*rr
    x0=x+(W-2*w-GAP)/2;y0=y+(H-2*h-GAP)/2
    return [(n,x0+(k%2)*(w+GAP),y0+(k//2)*(h+GAP),w,h) for k,n in enumerate(ims)]
L=dict(single=single,duo=duo,collage=collage,collageR=collageR,row=row,grid=grid)
FULL=(90,70,1740,940); CAPA=(90,50,1740,790); NAMEA=(90,140,1740,640)
scenes=[ # layout, imgs, dur, caption(small,big,side), names
 ('single',['43'],4.5,None),
 ('single',['41'],5,('14 de Dezembro','34.º Aniversário da Assembleia Nacional')),
 ('single',['45'],5,None),
 ('duo',['21','05'],5,('Homenagem','34 funcionários distinguidos')),
 ('collage',['09','32','11'],5.5,('Dez distinções','Diplomas de Mérito')),
 ('duo',['28','37'],4.5,None),
 ('duo',['34','14'],4.5,None),
 ('collageR',['06','13','15'],5.5,('Vinte e quatro','Menções Honrosas')),
 ('collage',['17','18','19'],4.5,None),
 ('duo',['23','24'],4.5,None),
 ('collageR',['25','27','38'],4.5,None),
 ('duo',['39','40'],4.5,None),
 ('row',['10','33','35'],7.5,'SG'),
 ('collage',['16','20','31'],4.5,None),
 ('collageR',['12','26','29'],5,('Reconhecimento Institucional','Homenagem aos antigos Secretários-Gerais')),
 ('grid',['01','30','08','07'],4.5,None),
 ('single',['22'],7,('Fotografia de família','Uma só família parlamentar')),
]
NAMES=[('Antigo Secretário-Geral','Diogo de Jesus'),('Antigo Secretário-Geral','Pedro de Neri'),('A título póstumo','Eduardo Beny')]
html=[]
for k,(lay,ims,dur,cap) in enumerate(scenes):
    A=NAMEA if cap=='SG' else (CAPA if cap else FULL)
    cards=L[lay](ims,A)
    ox=A[0]+A[2]/2;oy=A[1]+A[3]/2
    zm='zin' if k%2==0 else 'zout'
    h=[f'<!-- {k+1}: {" ".join(ims)} -->',f'<section class="scene photo {zm}" data-dur="{dur}">',
       f'  <div class="bg"><img src="img/{ims[0]}.jpg" alt=""></div>',
       f'  <div class="exit" style="transform-origin:{ox:.0f}px {oy:.0f}px"><div class="zoom" style="transform-origin:{ox:.0f}px {oy:.0f}px">']
    for j,(n,x,y,w,hh) in enumerate(cards):
        nm=''
        if cap=='SG':
            s,b=NAMES[j];nm=f'<div class="nm"><small>{s}</small><b>{b}</b></div>'
        h.append(f'    <div class="card" style="--i:{j};left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{hh:.0f}px"><img src="img/{n}.jpg" alt="">{nm}</div>')
    h.append('  </div></div>')
    if cap and cap!='SG':
        h.append(f'  <div class="cap"><span class="bar"></span><div class="t"><small style="--j:0">{cap[0]}</small><b style="--j:1">{cap[1]}</b></div></div>')
    h.append('</section>\n')
    html.append('\n'.join(h))
# split source
head,rest=src.split('<!-- 1 INTRO -->')
intro=re.search(r'(<section class="scene brand".*?</section>)',rest,re.S).group(1)
outro_start=rest.index('<!-- 18 OUTRO -->')
tail=rest[outro_start:]
css_new=open('/tmp/claude-0/s/155085317590/scratchpad/gen/photo.css').read()
# drop old transition/panel CSS
head=re.sub(r'/\* entry transitions.*?/\* ---------- caption ---------- \*/',css_new+'\n/* ---------- caption ---------- */',head,flags=re.S)
head=re.sub(r'/\* names on panels \*/.*?/\* ---------- intro / outro ---------- \*/','/* ---------- intro / outro ---------- */',head,flags=re.S)
out=head+'<!-- INTRO -->\n'+intro+'\n\n'+'\n'.join(html)+tail
open(D+'index.html','w').write(out)
print(sum(s[2] for s in scenes)+14)
