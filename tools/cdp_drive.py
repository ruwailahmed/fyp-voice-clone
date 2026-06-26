"""
Raw-CDP Colab driver (bypasses Playwright's browser-context management, which
breaks after Google sign-in adds a second context). Talks straight to the page
target's websocket.

Modes:
    probe   - report sign-in / runtime state
    run     - trigger Run-all, click 'Run anyway', wait + scrape PUBLIC_API_URL, wire frontend
    scrape  - just watch for the URL (if you triggered Run-all yourself)
"""
import json, sys, time, itertools, urllib.request
import websocket

CDP_HTTP = "http://localhost:9222"
FRONTEND = "file:///Users/m1pro/Code/fyp-voice-clone/frontend/index.html"


def page_target(match="colab.research"):
    ts = json.load(urllib.request.urlopen(CDP_HTTP + "/json/list", timeout=3))
    for t in ts:
        if t.get("type") == "page" and match in (t.get("url") or ""):
            return t
    return None


class CDP:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, max_size=None, suppress_origin=True)
        self.id = itertools.count(1)

    def send(self, method, params=None, timeout=30):
        i = next(self.id)
        self.ws.send(json.dumps({"id": i, "method": method, "params": params or {}}))
        self.ws.settimeout(timeout)
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == i:
                return msg

    def ev(self, expr):
        r = self.send("Runtime.evaluate",
                      {"expression": expr, "returnByValue": True, "awaitPromise": True})
        return r.get("result", {}).get("result", {}).get("value")

    def key(self, mods, key, code, vk):
        for typ in ("rawKeyDown", "keyUp"):
            self.send("Input.dispatchKeyEvent",
                      {"type": typ, "modifiers": mods, "key": key, "code": code,
                       "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk})


CLICK_JS = r"""
(function(rx){
  rx = new RegExp(rx, 'i');
  var els = Array.prototype.slice.call(document.querySelectorAll('a,button,div,span,paper-item,[role=button],[role=menuitem]'));
  for (var i=0;i<els.length;i++){
    var t=(els[i].textContent||'').trim();
    if (t && t.length<40 && rx.test(t)){
      var r=els[i].getBoundingClientRect();
      if (r.width>0 && r.height>0){ els[i].click(); return t; }
    }
  }
  return null;
})(%s)
"""

STATE_JS = r"""
(function(){
  var t=document.body.innerText||'';
  function has(rx){ return Array.prototype.slice.call(document.querySelectorAll('a,button,[role=button]'))
      .some(function(e){return new RegExp(rx,'i').test((e.textContent||'').trim());}); }
  return JSON.stringify({
    signin: has('^\\s*sign in\\s*$'),
    runAnyway: /run anyway/i.test(t),
    connected: /(RAM|Disk)/.test(t),
    hasURL: /PUBLIC_API_URL=/.test(t),
    title: document.title.slice(0,60)
  });
})()
"""


def connect():
    tgt = page_target()
    if not tgt:
        print("no colab page target"); sys.exit(2)
    return CDP(tgt["webSocketDebuggerUrl"])


def ax_click(c, rx):
    """Click a button by accessible name — pierces closed shadow DOM (Colab's trust dialog)."""
    import re as _re
    c.send("DOM.enable"); c.send("Accessibility.enable")
    tree = c.send("Accessibility.getFullAXTree")
    for n in tree.get("result", {}).get("nodes", []):
        role = (n.get("role") or {}).get("value") or ""
        name = (n.get("name") or {}).get("value") or ""
        if role == "button" and _re.search(rx, name, _re.I):
            bid = n.get("backendDOMNodeId")
            if not bid:
                continue
            try:
                q = c.send("DOM.getBoxModel", {"backendNodeId": bid})["result"]["model"]["content"]
                cx = (q[0]+q[2]+q[4]+q[6])/4; cy = (q[1]+q[3]+q[5]+q[7])/4
                c.send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": cx, "y": cy, "button": "left", "clickCount": 1})
                c.send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": cx, "y": cy, "button": "left", "clickCount": 1})
                return name
            except Exception:
                pass
    return None


def state(c):
    return json.loads(c.ev(STATE_JS))


def main(mode):
    c = connect()
    st = state(c)
    print("STATE:", st)

    if st["signin"]:
        print(">> NOT SIGNED IN — sign into Google in that Chrome window, then re-run.")
        return

    if mode == "probe":
        return

    if mode == "run":
        print(">> sending Run-all (Cmd+F9)")
        c.key(4, "F9", "F9", 120)          # Meta+F9
        time.sleep(1)
        c.key(2, "F9", "F9", 120)          # Ctrl+F9 fallback
        # dismiss the github trust dialog via AX-click (button is in closed shadow DOM)
        for _ in range(40):
            if json.loads(c.ev(STATE_JS)).get("runAnyway"):
                ax_click(c, r"run anyway")
                print(">> trust dialog dismissed (AX click)"); break
            time.sleep(1)

    # scrape loop (reconnect-resilient: a Colab page reload changes the target ws)
    print(">> waiting for PUBLIC_API_URL (installs ~6-9 min) ", end="", flush=True)
    url = None
    SCRAPE = r"(document.body.innerText.match(/PUBLIC_API_URL=(https:\/\/[-\w.]+\.trycloudflare\.com)/)||[])[1]||''"
    for _ in range(280):
        try:
            if c is None:
                c = connect()
            val = c.ev(SCRAPE)
            if val:
                url = val; break
            if json.loads(c.ev(STATE_JS)).get("runAnyway"):  # dismiss late dialogs
                ax_click(c, r"run anyway")
        except Exception:
            c = None  # drop + reconnect next tick
        print(".", end="", flush=True)
        time.sleep(3)

    if not url:
        print("\n>> TIMEOUT, no URL. Re-run mode 'scrape' if cells are still running.")
        return
    print("\n>> PUBLIC API URL:", url)
    open("/Users/m1pro/Code/fyp-voice-clone/.api_url.txt", "w").write(url)

    # wire the frontend localStorage (open a fresh tab to the local file)
    try:
        nt = json.load(urllib.request.urlopen(
            urllib.request.Request(CDP_HTTP + "/json/new?" + FRONTEND, method="PUT"), timeout=5))
        fc = CDP(nt["webSocketDebuggerUrl"])
        time.sleep(1)
        fc.ev("localStorage.setItem('api', %s)" % json.dumps(url))
        fc.send("Page.reload", {})
        print(">> frontend wired + opened — green dot should go live.")
    except Exception as e:
        print(">> auto-wire failed:", str(e)[:120], "-> paste", url, "into the frontend.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "run")
