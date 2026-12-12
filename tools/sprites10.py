"""Append 'pistola' icon (24px) to iconos.png/json."""
from PIL import Image, ImageDraw
import json
ic=json.load(open('sprites/iconos.json'));sh=Image.open('sprites/iconos.png').convert('RGBA')
if 'pistola' in ic: ic.remove('pistola'); sh=sh.crop((0,0,len(ic)*24,24))
im=Image.new('RGBA',(24,24),(0,0,0,0));d=ImageDraw.Draw(im)
O=(24,22,36,255);B=(54,56,66,255);L=(110,114,128,255);H=(96,64,40,255)
d.rectangle([3,7,20,11],fill=O);d.rectangle([4,8,19,10],fill=B);d.line([5,8,18,8],fill=L)   # slide
d.polygon([(6,11),(12,11),(11,20),(5,20)],fill=O);d.polygon([(7,12),(11,12),(10,19),(6,19)],fill=H)  # grip
d.line([(12,12),(14,14),(12,15)],fill=O)  # trigger guard
d.rectangle([19,7,20,8],fill=L);d.point((4,7),fill=L)
new=Image.new('RGBA',((len(ic)+1)*24,24),(0,0,0,0));new.paste(sh.crop((0,0,len(ic)*24,24)),(0,0));new.alpha_composite(im,(len(ic)*24,0))
ic.append('pistola');new.save('sprites/iconos.png');json.dump(ic,open('sprites/iconos.json','w'));print(ic)
