# Unscored: does LLAMA_ARG_CACHE_DISK give Ollama 0.40.26 any reuse after a restart? Own port, model folder and binary.
import http.client, json, os, signal, subprocess, time, sys
B = os.path.expanduser("~/save-chat-2026-12"); PORT = 11599; sys.argv = sys.argv or []
Q1 = "What code did the county surveyor paint on the boundary stone? Give the code first, then say in two sentences what else the nearby text is about."
Q2 = "What code was stamped on the ferryman's brass key? Give the code first, then say in two sentences what else the nearby text is about."
doc = json.load(open(f"{B}/prompts/llama31-8b.json"))["long"]["doc"]
user = lambda q: "Read this document, then answer the question at the end.\n\n" + doc + "\n\nQuestion: " + q
def req(path, body, t=900):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=t); c.request("POST" if body else "GET", path, json.dumps(body) if body else None); return json.loads(c.getresponse().read())
def start(log, disk, how):
    env = {**os.environ, "OLLAMA_HOST": f"127.0.0.1:{PORT}", "OLLAMA_MODELS": f"{B}/ollama-models", "OLLAMA_DEBUG": "1", "HOME": f"{B}/ollama-home"}
    if disk: env["LLAMA_ARG_CACHE_DISK"] = disk
    p = subprocess.Popen([f"{B}/ollama-0.40.26/bin/ollama", "serve"], stdout=open(log, "ab"), stderr=subprocess.STDOUT, env=env)
    for _ in range(200):
        try: print(how, req("/api/version", None)); return p
        except OSError: time.sleep(.2)
def chat(q):
    r = req("/api/chat", {"model": "l31", "messages": [{"role": "user", "content": user(q)}], "stream": False, "keep_alive": "10m", "options": {"num_ctx": 17408, "temperature": 0, "seed": 1, "num_predict": 96}})
    return {k: r.get(k) for k in ("prompt_eval_count", "prompt_eval_cached_count", "prompt_eval_duration", "load_duration", "error")}
os.makedirs(f"{B}/ollama-home", exist_ok=True); os.makedirs(f"{B}/ollama-models", exist_ok=True)
for name, disk in (("plain", None), ("cache-disk", f"{B}/ollama-cache")):
    if disk: os.makedirs(disk, exist_ok=True)
    log = f"{B}/ollama-{name}.log"; p = start(log, disk, name)
    if name == "plain":
        open(f"{B}/Modelfile", "w").write(f"FROM {B}/model/Llama-3.1-8B-Instruct-Q4_K_M.gguf\n")
        env = {**os.environ, "OLLAMA_HOST": f"127.0.0.1:{PORT}", "HOME": f"{B}/ollama-home"}; subprocess.run([f"{B}/ollama-0.40.26/bin/ollama", "create", "l31", "-f", f"{B}/Modelfile"], env=env, capture_output=True)
    print(name, "first", chat(Q1)); print(name, "warm new question", chat(Q2)); print(name, "files", os.listdir(disk) if disk else None)
    p.send_signal(signal.SIGTERM); p.wait(120); time.sleep(2); print(name, "files after stop", [(f, os.path.getsize(f"{disk}/{f}")) for f in os.listdir(disk)] if disk else None)
    p = start(log, disk, name + " restarted"); print(name, "after restart, new question", chat(Q2)); p.send_signal(signal.SIGTERM); p.wait(120); time.sleep(2)
