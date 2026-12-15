import re,sys
sys.argv=['x']
from PIL import Image
D='/home/user/Academia-/video-v2/'
src=open(D+'index.html').read()
R={}
def r(n):
    if n not in R:
        w,h=Image.open(f'{D}img/{n}.jpg').size;R[n]=w/h
    return R[n]
G=34
def single(ims,A):
    x,y,W,H=A;w=W;h=w/r(ims[0]);return [(ims[0],x,y+(H-h)/2,w,h)]
def duo(ims,A):
    x,y,W,H=A;st=50;w=W-st;hs=[w/r(n) for n in ims]
    if sum(hs)+G>H:k=(H-G)/(sum(hs));w*=k;hs=[h*k for h in hs]
    x0=x+(W-w-st)/2;y0=y+(H-sum(hs)-G)/2
    return [(ims[0],x0,y0,w,hs[0]),(ims[1],x0+st,y0+hs[0]+G,w,hs[1])]
def collage(ims,A,flip=False):
    x,y,W,H=A;r1,r2,r3=map(r,ims);c=(W-G)/2;h1=W/r1;h2=max(c/r2,c/r3)
    tot=h1+G+h2;y0=y+(H-tot)/2
    big=(ims[0],x,y0+(h2+G if flip else 0),W,h1)
    yb=y0 if flip else y0+h1+G
    return [big,(ims[1],x,yb+(h2-c/r2)/2,c,c/r2),(ims[2],x+c+G,yb+(h2-c/r3)/2,c,c/r3)]
def collageR(ims,A):return collage(ims,A,True)
def grid(ims,A):
    x,y,W,H=A;rr=sum(map(r,ims))/4;w=(W-G)/2;h=w/rr;y0=y+(H-2*h-G)/2
    return [(n,x+(k%2)*(w+G),y0+(k//2)*(h+G),w,h) for k,n in enumerate(ims)]
def zig(ims,A):
    x,y,W,H=A;w=600;hs=[w/r(n) for n in ims];g=(H-sum(hs))/2;out=[];yy=y
    for k,n in enumerate(ims):
        out.append((n,x if k%2==0 else x+W-w,yy,w,hs[k]));yy+=hs[k]+g
    return out
L=dict(single=single,duo=duo,collage=collage,collageR=collageR,row=zig,grid=grid)
FULL=(50,230,980,1250); CAPA=(50,170,980,1150)
scenes=[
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
    A=(50,260,980,1180) if cap=='SG' else (CAPA if cap else FULL)
    cards=L[lay](ims,A);ox=A[0]+A[2]/2;oy=A[1]+A[3]/2
    zm='zin' if k%2==0 else 'zout'
    h=[f'<!-- {k+1}: {" ".join(ims)} -->',f'<section class="scene photo {zm}" data-dur="{dur}">',
       f'  <div class="bg"><img src="img/{ims[0]}.jpg" alt=""></div>',
       f'  <div class="exit" style="transform-origin:{ox:.0f}px {oy:.0f}px"><div class="zoom" style="transform-origin:{ox:.0f}px {oy:.0f}px">']
    for j,(n,x,y,w,hh) in enumerate(cards):
        nm=''
        if cap=='SG':
            s,b=NAMES[j];side='right' if j%2==0 else 'left'
            nm=f'<div class="nm {side}"><small>{s}</small><b>{b}</b></div>'
        h.append(f'    <div class="card" style="--i:{j};left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{hh:.0f}px"><img src="img/{n}.jpg" alt="">{nm}</div>')
    h.append('  </div></div>')
    if cap and cap!='SG':
        h.append(f'  <div class="cap"><span class="bar"></span><div class="t"><small style="--j:0">{cap[0]}</small><b style="--j:1">{cap[1]}</b></div></div>')
    h.append('</section>\n');html.append('\n'.join(h))
head,rest=src.split('<!-- INTRO -->')
intro=re.search(r'(<section class="scene brand".*?</section>)',rest,re.S).group(1)
tail=rest[rest.index('<!-- 18 OUTRO -->'):]
head=head.replace('width:1920px;height:1080px','width:1080px;height:1920px')
vcss='''
/* ---------- vertical 9:16 overrides ---------- */
.cap{left:60px;right:60px;bottom:420px;padding:26px 36px 26px 26px}
.cap b{font-size:44px}
.cap small{font-size:16px}
.nm{top:50%;left:auto;right:auto;width:390px;transform:translate(0,-30%);text-align:left}
.nm.right{left:calc(100% + 40px)}
.nm.left{right:calc(100% + 40px);text-align:right}
.nm::before{margin:0 0 14px}
.nm.left::before{margin:0 0 14px auto}
.nm b{font-size:38px}
.nm small{font-size:14px;letter-spacing:.22em}
.scene.active .nm{animation:nmIn .9s var(--ease) both;animation-delay:calc(var(--i,0)*.2s + 1.2s)}
@keyframes nmIn{from{opacity:0;transform:translate(0,0)}to{opacity:1;transform:translate(0,-50%)}}
.halo,.ring,.logoBig,.shine,.rays{top:36%!important}
.btitle{top:1020px;padding:0 50px}
.btitle b{font-size:52px}
.btitle small{font-size:22px;letter-spacing:.4em}
@keyframes ln{from{opacity:1;transform:none;width:0}to{opacity:1;transform:none;width:560px}}
'''
head=head.replace('</style>',vcss+'</style>')
tail=tail.replace('innerWidth/1920,innerHeight/1080','innerWidth/1080,innerHeight/1920')
open(D+'tiktok.html','w').write(head+'<!-- INTRO -->\n'+intro+'\n\n'+'\n'.join(html)+tail)
