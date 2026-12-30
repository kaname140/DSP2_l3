from functools import lru_cache
from math import sin, cos
import random
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from game import HANDS, ZONES

SKIES = [('479ceb','ffeeab'), ('116567','add88b'), ('4896ee','fff4fa'),
         ('8d509e','ffaf66'), ('131e53','796eb7'), ('080f32','295985'),
         ('190f43','ac51aa')]
INK, GOLD, MINT = '#101931', '#ffdb68', '#66f2d0'


@lru_cache(None)
def font(size):
    return ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc', size)


@lru_cache(7)
def sky(zone):
    rng = random.Random(zone)
    colors = [tuple(bytes.fromhex(c)) for c in SKIES[zone]]
    im = Image.fromarray(np.linspace(*colors, 90, dtype=np.uint8)[:,None,:]).resize((144,90))
    d = ImageDraw.Draw(im)
    if zone >= 4:
        for _ in range(160):
            d.point((rng.randrange(144),rng.randrange(90)), 'white')
    d.ellipse((109,7,129,27), GOLD if zone<4 else '#ebe4ff')
    if zone>=5:
        d.arc((101,13,137,21),0,360,'#fc99cd',2)
    if zone==6:
        for i in range(600):
            r = i/12
            d.point((72+r*cos(r/9),35+r*sin(r/9)*.4),'#ffccfa')
    if zone<4:
        for x in range(0,144,24):
            y = rng.randrange(7,30)
            d.rectangle((x,y,x+17,y+2),'#fff4de')
            d.rectangle((x+4,y-3,x+12,y),'#fff4de')
        for x in range(144):
            y = int(70+5*sin(x/9))
            d.line((x,y,x,90), ['#479969','#246355','#fafaff','#904673'][zone])
            if zone==1 and x%6==0:
                d.polygon([(x-4,y),(x,y-14),(x+4,y)],'#134543')
    return im.resize((1008,630),Image.Resampling.NEAREST)

CENTER = 504
TRAVEL = 2.65


@lru_cache(4)
def palm(hand):
    tile = Image.new('RGBA',(180,180))
    face = ImageFont.truetype('/System/Library/Fonts/Apple Color Emoji.ttc',160)
    ImageDraw.Draw(tile).text((10,10), ('✊','✌','✋')[hand], font=face, embedded_color=True)
    return tile.crop(tile.getbbox())


@lru_cache(7)
def hall(zone):
    im = sky(zone).copy()
    d = ImageDraw.Draw(im)
    # Twin stone arcades and brass lanterns framing the open stairwell.
    for side in (1,-1):
        def rect(a,b,c,e,color):
            x,y = sorted((CENTER+side*a,CENTER+side*c))
            d.rectangle((x,b,y,e),color)
        for x,w,h in [(130,33,255),(250,55,334),(406,98,429)]:
            rect(x,0,x+w,h,'#262440')
            for y in range(h,-1,-46):
                rect(x+4,y-43,x+w-5,y-2,'#514968')
                rect(x+5,y-42,x+10,y-2,'#87758a')
            for y in (h-28, 28):
                rect(x-9,y,x+w+9,y+24,'#312e4b')
                rect(x-9,y,x+w+9,y+4,'#dda358')
            rect(x+w//2-2,0,x+w//2+2,136,'#30233b')
            for width,top,base,col in [(18,124,183,INK),(12,131,174,GOLD),
                                        (5,133,171,'#fffbe3'),(22,121,126,'#b47b44')]:
                rect(x+w//2-width,top,x+w//2+width,base,col)
        for i in range(3):
            a=100+i*10
            d.line([(504+side*a,0),(504+side*(a+48),56),
                    (504+side*(a+48),106)],['#322a49',GOLD,'#59476a'][i],10)
    return im


def stairs(im,steps):
    d=ImageDraw.Draw(im)
    # Project treads and risers relative to a moving first-person camera.
    d.polygon([(420,194),(588,194),(990,630),(18,630)],"#25243f")
    eye = steps - .12*sin(steps*6.283)
    def project(i,level):
        scale=580/(4+i-steps)
        return 2.7*scale, 278+(2.25+.31*(eye-level))*scale
    for i in range(int(steps)+21,int(steps)-1,-1):
        a,y=project(i,i)
        b,z=project(i+1,i)
        _,top=project(i+1,i+1)
        d.polygon([(504-a,y),(504+a,y),(504+b,z),(504-b,z)],'#81738a')
        d.rectangle((504-b,top,504+b,z),'#393651')
        d.line((504-b,top,504+b,top),'#f1c578',max(1,int(b/82)))
        for side in (-1,1):
            def edge(r,s):
                return [(504+side*a*r,y),(504+side*a*s,y),
                        (504+side*b*s,z),(504+side*b*r,z)]
            d.polygon(edge(0,.52),'#983651')
            d.polygon(edge(.47,.49),GOLD)
            d.polygon(edge(.89,1.15),'#25243f')
            d.polygon(edge(.89,.93),'#c28d55')
            for factor,color in [(.52,'#59233c'),(.48,'#b88357'),(.455,'#65203d')]:
                d.rectangle((504-b*factor,top,504+b*factor,z),color)


def pit(im,t,zone):
    d=ImageDraw.Draw(im)
    depth=max(0,(t-.28)/.72)**2*12
    opening=min(1,t/.28)
    for i in range(27,int(depth),-1):
        if i-depth < 0.8:  # This ring is entirely outside the viewport.
            continue
        w=560/(i-depth)**.88
        h=w*.68
        shade=min(230,max(14,int(100/(i-depth)**.55)))
        d.rectangle((504-w,315-h,504+w,315+h),outline=(shade,)*3,
                    width=max(1,int(.07*w)))
    if opening<1:
        floor=hall(zone).copy()
        stairs(floor,0)
        floor=floor.convert('L').convert('RGB')
        gap=int(504*opening)
        for x in (-gap,504+gap):
            im.paste(floor.crop((0 if x<=0 else 504,0,504 if x<=0 else 1008,630)),(x,0))


def draw(tower, phase, cam, hand, cpu, progress, elapsed, delta, demo):
    moving=phase in ('win','lose') and .85<=elapsed<TRAVEL
    t=max(0,min(1,(elapsed-.85)/(TRAVEL-.85)))
    zone=min(6,(tower.floor-delta)//5) if phase in ('win','lose') and t<.5 else tower.zone
    im=hall(zone).copy()
    stairs(im, 8*(t*t*(3-2*t)) if moving and phase=='win' else 0)
    if phase=='lose':
        if moving:
            im=Image.new('RGB',im.size,'#070710')
            pit(im,t,zone)
        else:
            im=Image.fromarray(cv2.GaussianBlur(np.asarray(im),(15,15),4)).convert('L').convert('RGB')
    if phase=='draw' and elapsed<.55:
        im=im.transform(im.size,Image.Transform.AFFINE,(1,0,7*sin(elapsed*70),0,1,0))
    d=ImageDraw.Draw(im)
    def text(x,y,msg,size,color='white'):
        d.text((x,y),msg,font=font(size),anchor='mm',fill=color,stroke_width=1,stroke_fill=INK)
    def box(x,y,w,h,outline='#877794'):
        d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),13,INK,outline,2)
    box(135,52,222,62,GOLD)
    text(86,51,f'{tower.floor}F',28,GOLD)
    text(184,52,ZONES[tower.zone],19)
    box(863,52,238,62)
    text(810,51,f'{tower.streak} 連勝',19,MINT)
    text(923,51,f'最高 {tower.best}F',17)
    if moving:
        text(504,314,f'+{delta} F' if delta>0 else ('落下！' if delta else '1階でストップ！'),48,GOLD)
    else:
        box(504,36,174,40)
        text(504,35,'CPU   '+('？' if cpu is None else HANDS[cpu]),18,GOLD)
        size=154 if cpu is not None else 118
        bob=int(14*sin(elapsed*15)) if phase=='start' else 0
        sprite=palm(cpu if cpu is not None else 0)
        ratio=size/max(sprite.size)
        sprite=sprite.resize(tuple(round(k*ratio) for k in sprite.size),Image.Resampling.LANCZOS)
        im.paste(sprite,(504-sprite.width//2,145-sprite.height//2+bob),sprite)
        box(504,267,370,60,GOLD)
        label=dict(ready='じゃんけんタワー',start='じゃんけん、ぽん！',draw='あいこでしょ！',
                   choose='手をキープ！',win=f'勝利！  +{delta} F',lose=f'敗北   {delta} F')[phase]
        text(504,265,label,26,GOLD if phase=='win' else 'white')
        box(504,429,324,238,MINT)
        if cam is not None:
            h,w=cam.shape[:2]
            scale=max(300/w,166/h)
            frame=cv2.resize(cam,(round(w*scale),round(h*scale)))
            y,x=(frame.shape[0]-166)//2,(frame.shape[1]-300)//2
            im.paste(Image.fromarray(cv2.cvtColor(frame[y:y+166,x:x+300],cv2.COLOR_BGR2RGB)),(354,322))
        else:
            for i in range(3):
                icon=palm(i).copy()
                icon.thumbnail((66,72))
                x=410+94*i
                im.paste(icon,(x-icon.width//2,377-icon.height//2),icon)
                text(x,449,str(i+1)+' '+HANDS[i],15,MINT if i==hand else 'white')
        status=HANDS[hand] if hand is not None else ('キー入力待ち' if demo else '手を見せてください')
        text(504,510,'YOU   '+status,18,MINT)
        d.rectangle((354,531,654,536),'#41445b')
        if progress:
            d.rectangle((354,531,354+300*progress,536),MINT)
        tip={'ready':'SPACE でスタート','win':'SPACE で次の対戦','lose':'SPACE で次の対戦',
             'draw':'同じ階でもう一度','start':'合図のあとに手を出そう',
             'choose':'1・2・3 で選択' if demo else '同じ手を0.5秒キープ'}[phase]
        box(504,588,404,46)
        text(504,587,tip+'     /     ESC で終了',16)
    if phase=='win' and elapsed<TRAVEL:
        rng=random.Random(44)
        for i in range(min(250,65+tower.streak*20)):
            u=elapsed/2
            x=u*rng.uniform(150,630)
            if i%2: x=1008-x
            y=470-u*rng.uniform(1200,1850)+1450*u*u
            d.rectangle((x,y,x+6,y+11),rng.choice([GOLD,MINT,'#ff7191','white']))
    return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
