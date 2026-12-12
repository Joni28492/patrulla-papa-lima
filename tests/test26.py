import pathlib, os
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':os.environ['CHROME']} if os.environ.get('CHROME') else {}))
        for name,vp,mob in [('desk',{'width':1000,'height':700},False),('mob',{'width':390,'height':760},True)]:
            pg=await b.new_page(viewport=vp,has_touch=mob,is_mobile=mob)
            errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto(pathlib.Path('index.html').resolve().as_uri());await pg.wait_for_timeout(1500)
            await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
            await pg.locator('#card button:has-text("Empezar patrulla")').click();await pg.wait_for_timeout(200)
            # fire scene mission
            r={}
            r['fire']=await pg.evaluate("""(()=>{const n=D.streets[5];mission={kind:'street',name:n,text:'Contenedor ardiendo en <b>'+n+'</b>.',limit:200,left:200,dp:1,dn:'x'};makeScene(mission);mission.name='zzz';mission.name='zzz';
              const f=scene.find(d=>d.fire);P.x=f.x;P.y=f.y+40;if(!footFree(P.x,P.y)){freeSpot&&0}
              fxTriggers(.016);return [scene.length,!!sceneBoom&&sceneBoom.done,FXL.map(f=>f.k)];})()""")
            # splash: step on a puddle
            r['splash']=await pg.evaluate("""(()=>{const d=decals.find(d=>d.r===0);P.veh=null;P.x=d.x;P.y=d.y-1;P.moving=true;stepT=0;fxTriggers(.016);return FXL.map(f=>f.k).slice(-2)})()""")
            for k in range(12):
                await pg.evaluate("updFX(.05)")
            await pg.evaluate("(()=>{const f=scene.find(d=>d.fire);P.x=f.x;P.y=f.y+40;$('toast').style.display='none';spawnFX('explosion',f.x+30,f.y,{sc:1.4,t:.25});spawnFX('salpicadura_agua',P.x-20,P.y,{t:.1});spawnFX('golpe',P.x+20,P.y,{t:.05})})()")
            await pg.wait_for_timeout(120);await pg.screenshot(path=f'build/s26_{name}_fire.png')
            # success extinguishes
            await pg.evaluate("success()");await pg.wait_for_timeout(100)
            r['ext']=await pg.evaluate("[scene.some(d=>d.fire),FXL.filter(f=>f.k==='extintor').length]")
            await pg.evaluate("pause2&&0");
            # elec scene
            await pg.evaluate("""(()=>{state='play';show(true);const n=D.streets[9];mission={kind:'street',name:n,text:'Cuadro eléctrico chisporroteando en <b>'+n+'</b>.',limit:200,left:200,dp:1,dn:'x'};makeScene(mission);mission.name='zzz';const e=scene.find(d=>d.spark);P.x=e.x;P.y=e.y+30;sparkT=0;fxTriggers(.016);$('toast').style.display='none';})()""")
            await pg.wait_for_timeout(150);await pg.screenshot(path=f'build/s26_{name}_elec.png')
            # gallery
            await pg.evaluate("pause()");await pg.locator('#card button:has-text("Efectos")').click();await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'build/s26_{name}_gal.png')
            r['gal']=await pg.evaluate("document.querySelectorAll('#fxg canvas').length")
            await pg.locator('#card button:has-text("Volver")').click();await pg.wait_for_timeout(100)
            # drive crash
            r['crash']=await pg.evaluate("(()=>{crashCd=0;crashFX(P.x,P.y);return FXL.slice(-2).map(f=>f.k)})()")
            print(name,errs,r)
        await b.close()
asyncio.run(main())
