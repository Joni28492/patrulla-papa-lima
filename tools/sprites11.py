"""Append police attack frames for down/up views to policia.png:
rows 11 baton-down, 12 shoot-down, 13 baton-up, 14 shoot-up (4 frames each)."""
from PIL import Image, ImageDraw
S=32;OUT=(24,22,36,255)
sh=Image.open('sprites/policia.png').convert('RGBA');sh=sh.crop((0,0,4*S,11*S))
def outline(img):
    w,h=img.size;px=img.load();o=img.copy();po=o.load()
    for y in range(h):
        for x in range(w):
            if px[x,y][3]==0:
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    nx,ny=x+dx,y+dy
                    if 0<=nx<w and 0<=ny<h and px[nx,ny][3]>0 and px[nx,ny][:3]!=OUT[:3]:po[x,y]=OUT;break
    return o
def strip_outline(img):
    px=img.load()
    for y in range(S):
        for x in range(S):
            if px[x,y][:3]==OUT[:3]:px[x,y]=(0,0,0,0)
    return img
base={'down':sh.crop((0,0,S,S)),'up':sh.crop((0,3*S,S,4*S))}
SLV=base['down'].getpixel((9,18));SKIN=(244,196,160,255);BLK=(22,22,26,255);GUN=(84,86,96,255);FL=(255,160,40,255);FL2=(255,246,150,255)
def clear_arm(img,side):
    px=img.load();xs=range(8,11) if side=='L' else range(21,24)
    for y in range(16,24):
        for x in xs:px[x,y]=(0,0,0,0)
def arm(d,sh_,hand,w=3):
    d.line([sh_,hand],fill=SLV,width=w);d.rectangle([hand[0]-1,hand[1]-1,hand[0],hand[1]],fill=SKIN)
def frame(view,kind,f):
    im=strip_outline(base[view].copy());d=ImageDraw.Draw(im)
    if kind=='baton':
        if view=='down':
            clear_arm(im,'L');hand,tip=[((7,12),(5,4)),((10,9),(16,3)),((10,22),(7,30)),((8,21),(4,26))][f]
            arm(d,(10,17),hand);d.line([hand,tip],fill=BLK,width=2)
        else:
            clear_arm(im,'R');hand,tip=[((24,12),(26,4)),((21,9),(15,3)),((20,13),(16,6)),((23,21),(27,26))][f]
            d.line([hand,tip],fill=BLK,width=2);arm(d,(21,17),hand)
    else:
        clear_arm(im,'L');clear_arm(im,'R')
        if view=='down':
            hy=[22,21,21,21][f];hl,hr=[((12,22),(19,22)),((15,hy),(16,hy))][min(f,1)]
            arm(d,(10,17),hl);arm(d,(21,17),hr)
            if f>0:d.rectangle([14,hy+1,17,hy+3],fill=GUN);d.rectangle([15,hy+2,16,hy+3],fill=BLK)
            if f==2:
                d.polygon([(15.5,hy+3),(12,hy+8),(15.5,hy+6),(19,hy+8)],fill=FL);d.rectangle([15,hy+4,16,hy+6],fill=FL2)
        else:
            hl,hr=[((11,19),(20,19)),((13,15),(18,15))][min(f,1)]
            arm(d,(10,17),hl);arm(d,(21,17),hr)
            if f==2:d.polygon([(15.5,0),(13,4),(15.5,3),(18,4)],fill=FL);d.rectangle([15,1,16,3],fill=FL2)
    return outline(im)
new=Image.new('RGBA',(4*S,15*S),(0,0,0,0));new.paste(sh,(0,0))
for r,(v,k) in enumerate([('down','baton'),('down','shoot'),('up','baton'),('up','shoot')]):
    for f in range(4):new.paste(frame(v,k,f),(f*S,(11+r)*S))
new.save('sprites/policia.png')
pv=new.crop((0,9*S,4*S,15*S)).resize((4*S*4,6*S*4),Image.NEAREST);bg=Image.new('RGBA',pv.size,(90,140,100,255));bg.alpha_composite(pv);bg.save('build/ataques_preview.png')
