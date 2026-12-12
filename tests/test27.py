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
            r={}
            r['eq']=await pg.evaluate("[INV.eq.arma,INV.eq.mano_der,getComputedStyle($('fight')).display]")
            # pelea mission with aggressor
            r['m']=await pg.evaluate("""(()=>{const n=D.streets[7];mission={kind:'street',name:n,text:'Pelea en la vía pública en <b>'+n+'</b>.',limit:300,left:300,dp:1,dn:'x'};makeScene(mission);const h=mission.host;h.armed=false;
              P.x=h.x-30;P.y=h.y;P.face=1;if(!footFree(P.x,P.y)){P.x=h.x+30;P.face=-1;}return [!!h,h.hp,arrived()]})()""")
            await pg.wait_for_timeout(1500)  # aggressor approaches
            r['approach']=await pg.evaluate("Math.round(Math.hypot(mission.host.x-P.x,mission.host.y-P.y))")
            # baton hits
            out=[]
            for i in range(4):
                await pg.evaluate("(()=>{const h=mission.host;P.face=h.x>=P.x?1:-1;h.y=P.y;h.x=P.x+P.face*9;P.atk=null;P.stun=0;startAtk('porra')})()")
                await pg.wait_for_timeout(250)
                if i==0: await pg.screenshot(path=f'build/s27_{name}_porra.png')
                await pg.wait_for_timeout(300)
                out.append(await pg.evaluate("[mission.host.hp,!!mission.host.reduced,score]"))
            r['hits']=out
            await pg.evaluate("updAct()");r['act']=await pg.evaluate("$('act').textContent")
            await pg.screenshot(path=f'build/s27_{name}_reduced.png')
            await pg.evaluate("doAct()");await pg.wait_for_timeout(400)
            r['after']=await pg.evaluate("[score,state,$('card').querySelector('h1,h2')?.textContent]")
            # shoot a wall/civilian in free patrol
            await pg.evaluate("(()=>{if(state!=='play'){endMission&&0;}state='play';show(true);mission=null;const c=peds.find(p=>!p.hostile&&Math.hypot(p.x-P.x,p.y-P.y)<400)||peds[0];P.x=c.x-25;P.y=c.y;P.face=1;c.wait=50;P.atk=null;P.stun=0;startAtk('disparo');window._c=c})()")
            await pg.wait_for_timeout(230);await pg.screenshot(path=f'build/s27_{name}_shot.png');await pg.wait_for_timeout(400)
            r['shot']=await pg.evaluate("[score,_c.hurt>0,$('toast').textContent.slice(0,60)]")
            await pg.evaluate("openInv('play')");await pg.wait_for_timeout(200);await pg.screenshot(path=f'build/s27_{name}_inv.png')
            print(name,errs,r)
        await b.close()
asyncio.run(main())
