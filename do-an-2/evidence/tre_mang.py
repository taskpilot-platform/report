"""TCP proxy chèn độ trễ cố định cho mỗi chiều. Dùng: python tre.py <cổng nghe> <cổng đích> <giây mỗi chiều> [tự đo]"""
import asyncio,sys,time,statistics as st,ctypes
if sys.platform=='win32': ctypes.windll.winmm.timeBeginPeriod(1)
L,T,D=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3])
async def pipe(r,w):
    q=asyncio.Queue()
    async def rd():
        try:
            while True:
                b=await r.read(65536); await q.put((time.perf_counter()+D,b))
                if not b: break
        except Exception: await q.put((time.perf_counter(),b''))
    t=asyncio.create_task(rd())
    try:
        while True:
            at,b=await q.get()
            while (left:=at-time.perf_counter())>0: await asyncio.sleep(left if left>0.02 else 0.001)
            if not b: break
            w.write(b); await w.drain()
    except Exception: pass
    finally:
        t.cancel()
        try: w.close()
        except Exception: pass
async def on(r,w):
    try: r2,w2=await asyncio.open_connection('127.0.0.1',T)
    except Exception: w.close(); return
    await asyncio.gather(pipe(r,w2),pipe(r2,w))
async def main():
    s=await asyncio.start_server(on,'127.0.0.1',L)
    if len(sys.argv)>4:
        async def echo(r,w):
            while b:=await r.read(100): w.write(b); await w.drain()
        await asyncio.start_server(echo,'127.0.0.1',T); r,w=await asyncio.open_connection('127.0.0.1',L); v=[]
        for _ in range(15):
            a=time.perf_counter(); w.write(b'x'*40); await w.drain(); await r.read(100); v.append((time.perf_counter()-a)*1000)
        print(f'khu hoi do duoc: trung binh {st.mean(v[1:]):.1f} ms, lon nhat {max(v[1:]):.1f}'); return
    async with s: await s.serve_forever()
asyncio.run(main())
