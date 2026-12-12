import json, base64, sys
t=open(sys.argv[1] if len(sys.argv)>1 else 'src/game_template.html').read()
d=json.load(open('osm/data.json'))
drop_s={'Senda ciclista','Calle Doctor Marañon','Plaza de Pedro Menéndez','Camino de Gaxín'}
d['streets']=[s for s in d['streets'] if s not in drop_s]
d['streets']=[s for s in d['streets'] if len(s)>6 and s[0].isupper() and ' ' in s]
drop_p={'Santo Tomás','Asepeyo','Centro Meanas','Clínica Internacional CentroMeanas','El tratante','La Monstrua','Casa del Ratoncito Pérez'}
d['pois']=[p for p in d['pois'] if p['n'] not in drop_p]
for s in d['shops']:
    if s['s']=='Calle Doctor Marañon': s['s']='Calle Doctor Marañón'
b64=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
names=['policia','senora','ejecutivo','joven','nina','repartidor','perro','gato','paloma','gaviota','suelo','senales','iconos','k9','ciclista1','ciclista2','patinete1','patinete2','urbano','efectos','eq_casco','eq_chaleco_reflectante','eq_chaleco_antibalas','eq_escudo']+['coche_'+c for c in ['rojo','azul','amarillo','gris','verde','blanco','policia','policia_ra','furgon_atestados','furgon_atestados_ra','grua','moto_policia','moto_policia_ra','moto_policia_aparcada','moto_policia_aparcada_ra']]
sheets={n:b64(f'sprites/{n}.png') for n in names}
from PIL import Image
import io
Image.MAX_IMAGE_PIXELS=None; full=Image.open('osm/map_rpg.png'); TP=1024; tiles=[]
for y0 in range(0,full.height,TP):
    for x0 in range(0,full.width,TP):
        tile=full.crop((x0,y0,min(full.width,x0+TP),min(full.height,y0+TP))); bio=io.BytesIO(); tile.save(bio,'PNG',optimize=True)
        tiles.append([x0/2,y0/2,tile.width/2,tile.height/2,'data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode()])
small=full.convert('RGB').resize((full.width//8,full.height//8),Image.BOX).convert('P',palette=Image.ADAPTIVE,colors=128); bio=io.BytesIO(); small.save(bio,'PNG',optimize=True)
h=t.replace('__TILES__',json.dumps(tiles)).replace('__MAPSMALL__','data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode()).replace('__TILEPX__',str(TP)).replace('__SHEETS__',json.dumps(sheets)).replace('__ROADS__',open('osm/roads.json').read()).replace('__SIGNMETA__',open('sprites/senales.json').read()).replace('__URBMETA__',open('sprites/urbano.json').read()).replace('__FXMETA__',open('sprites/efectos.json').read()).replace('__ICONS__',open('sprites/iconos.json').read()).replace('__DATA__',json.dumps(d,ensure_ascii=False,separators=(',',':')))
open('index.html','w').write(h);print(len(h))
