"""Fake ComfyUI: sends execution_success at once, puts outputs in /history only 1.5 s later (the 2026-12-09 race).
Old behaviour (one read) must come back empty; run_one() must return the outputs, with the time taken before the wait.
  python test_history_race.py      (any venv with aiohttp + numpy; no GPU, no ComfyUI)"""
import asyncio, os, sys, time
import aiohttp
from aiohttp import web
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_arm
LATE = 1.5
done_at, socks = {}, []

async def ws(req):
    s = web.WebSocketResponse(); await s.prepare(req); socks.append(s)
    async for _ in s: pass
    return s
async def prompt(req):
    async def finish():
        await asyncio.sleep(0.3); done_at["p"] = time.time()
        await socks[0].send_json({"type": "execution_success", "data": {"prompt_id": "p"}})
    asyncio.create_task(finish())
    return web.json_response({"prompt_id": "p"})
async def history(req):
    ready = "p" in done_at and time.time() - done_at["p"] > LATE
    return web.json_response({"p": {"outputs": {"save": {"images": [{"filename": "x.mp4"}]}}}} if ready else {})

async def main():
    app = web.Application(); app.add_routes([web.get("/ws", ws), web.post("/prompt", prompt), web.get("/history/{id}", history)])
    r = web.AppRunner(app); await r.setup(); site = web.TCPSite(r, "127.0.0.1", 0); await site.start()
    run_arm.URL = f"http://127.0.0.1:{site._server.sockets[0].getsockname()[1]}"
    async with aiohttp.ClientSession() as sess, sess.ws_connect(run_arm.URL + "/ws") as w:
        res = await run_arm.run_one(sess, w, "c", {}, "t")
        done_at["p"] = time.time()
        async with sess.get(run_arm.URL + "/history/p") as h: old = (await h.json()).get("p", {}).get("outputs", {})
    assert old == {}, "the fake server should reproduce the race"
    assert res["outputs"] and res["history_wait_s"] >= LATE - 0.3, res
    assert res["seconds"] < 1.0, res
    print("OK", {k: res[k] for k in ("seconds", "history_wait_s")}, "single read gives", old, flush=True)
    os._exit(0)
asyncio.run(main())
