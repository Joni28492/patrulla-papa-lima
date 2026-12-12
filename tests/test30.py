import pathlib, os
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':os.environ['CHROME']} if os.environ.get('CHROME') else {}))
        for name,vp,mob in [('desk',{'width':1000,'height':700},False),('mob',{'width':390,'height':760},True)]:
            pg=await b.new_page(viewport=vp,has_touch=mob,is_mobile=mob);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto(pathlib.Path('index.html').resolve().as_uri());await pg.wait_for_timeout(2500)
            await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(2500)
            await pg.locator('#card button:has-text("Empezar patrulla")').click();await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'build/s30_{name}_start.png')
            r={}
            r['parked']=await pg.evaluate("parkedList.map(v=>[v.k,roadOk(v.x,v.y)])")
            # enter police car and try to drive off road
            r['drive']=await pg.evaluate("""(()=>{const v=parkedList.find(q=>q.k==='policia');P.x=v.x;P.y=v.y+8;updAct();doAct();if(!P.veh)return 'noveh';
              let off=0,steps=0;for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const sx=P.x,sy=P.y;for(let i=0;i<300;i++){const nx=P.x+dx,ny=P.y+dy;if(driveFree(nx,ny)){P.x=nx;P.y=ny;steps++;if(!roadOk(P.x,P.y))off++;}else break;}P.x=sx;P.y=sy;}return [steps,off]})()""")
            # church view
            await pg.evaluate("(()=>{P.veh=null;P.x=1714;P.y=300;$('toast').style.display='none'})()");await pg.wait_for_timeout(400)
            await pg.screenshot(path=f'build/s30_{name}_church.png')
            print(name,errs,r)
        await b.close()
asyncio.run(main())
