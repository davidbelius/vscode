#!/usr/bin/env python3
import argparse, base64, json, os, socket, struct, sys, time, urllib.parse, urllib.request

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CDP_SOCKET_TIMEOUT_SECONDS = 15

class WS:
    def __init__(self, url):
        u=urllib.parse.urlparse(url); self.s=socket.create_connection((u.hostname,u.port), timeout=CDP_SOCKET_TIMEOUT_SECONDS)
        # A stalled renderer must turn into a bounded, recorded test failure.
        # Previously one lost CDP reply could leave a whole GUI matrix hung.
        self.s.settimeout(CDP_SOCKET_TIMEOUT_SECONDS)
        key=base64.b64encode(os.urandom(16)).decode()
        req=(f"GET {u.path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.s.sendall(req.encode()); buf=b''
        while b'\r\n\r\n' not in buf:
            chunk = self.s.recv(4096)
            if not chunk: raise ConnectionError('DevTools closed during WebSocket handshake')
            buf += chunk
        if b' 101 ' not in buf.split(b'\r\n',1)[0]: raise RuntimeError(buf[:300])
        self.n=0
    def send(self,obj):
        data=json.dumps(obj).encode(); mask=os.urandom(4); n=len(data)
        hdr=bytearray([0x81]); hdr += bytes([0x80|n]) if n<126 else bytes([0x80|126])+struct.pack('!H',n) if n<65536 else bytes([0x80|127])+struct.pack('!Q',n)
        self.s.sendall(hdr+mask+bytes(b^mask[i%4] for i,b in enumerate(data)))
    def _exact(self,n):
        b=b''
        while len(b)<n:
            chunk=self.s.recv(n-len(b))
            if not chunk: raise ConnectionError('DevTools closed during WebSocket frame')
            b+=chunk
        return b
    def recv(self):
        h=self._exact(2); n=h[1]&127
        if n==126:n=struct.unpack('!H',self._exact(2))[0]
        elif n==127:n=struct.unpack('!Q',self._exact(8))[0]
        if h[1]&128: mask=self._exact(4)
        data=self._exact(n)
        return json.loads(data)
    def call(self,method,params=None):
        self.n+=1; i=self.n; self.send({'id':i,'method':method,'params':params or {}})
        while True:
            r=self.recv()
            if r.get('id')==i:return r

def main():
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=19351); p.add_argument('--passive',action='store_true'); p.add_argument('action'); p.add_argument('value',nargs='?'); a=p.parse_args()
    if a.passive and a.action not in ('eval', 'text', 'screenshot', 'targets'):
        p.error('passive observation supports only eval, text and screenshot')
    pages=json.load(urllib.request.urlopen(f'http://127.0.0.1:{a.port}/json/list', timeout=CDP_SOCKET_TIMEOUT_SECONDS))
    # Remote workspace navigation can temporarily leave both the superseded
    # local workbench renderer and the connected remote renderer in the CDP
    # target list. `/json/list` does not guarantee that the active renderer is
    # first. Select the focused/visible workbench before evaluating assertions;
    # otherwise input reaches the real window while reads inspect stale DOM.
    candidates=[]
    target_states=[]
    for order, page in enumerate(x for x in pages if x['type']=='page'):
        try:
            candidate=WS(page['webSocketDebuggerUrl'])
            state=candidate.call('Runtime.evaluate',{
                'expression':'({focus:document.hasFocus(),visibility:document.visibilityState,body:(document.body?.innerText||"").length,title:document.title,screenX,screenY,width:innerWidth,height:innerHeight,dpr:devicePixelRatio,menus:document.querySelectorAll(".monaco-menu").length})',
                'returnByValue':True,
            })['result']['result'].get('value') or {}
            score=(1000 if state.get('focus') else 0)+(100 if state.get('visibility')=='visible' else 0)+min(int(state.get('body') or 0),99999)/100000
            candidates.append((score,-order,candidate))
            target_states.append({'id':page['id'],'url':page.get('url'),'state':state,'score':score})
        except Exception:
            continue
    if not candidates:
        raise RuntimeError('no usable page target exposed by VS Code')
    if a.action == 'targets':
        print(json.dumps(target_states, indent=2))
        for _, _, candidate in candidates: candidate.s.close()
        return
    _,_,w=max(candidates,key=lambda item:(item[0],item[1]))
    for _, _, other in candidates:
        if other is not w: other.s.close()
    # Observation must not steal focus during reconnect, dialogs or GUI input.
    if a.action not in ('eval', 'text', 'screenshot'):
        w.call('Page.bringToFront')
    def key(chord):
        bits=chord.lower().split('+'); name=bits[-1]; mods=(2 if 'ctrl' in bits else 0)|(1 if 'alt' in bits else 0)|(8 if 'shift' in bits else 0)|(4 if 'meta' in bits else 0)
        code='Key'+name.upper() if len(name)==1 and name.isalpha() else 'Digit'+name if len(name)==1 and name.isdigit() else {'`':'Backquote','f1':'F1','enter':'Enter','escape':'Escape'}.get(name,name)
        vk=ord(name.upper()) if len(name)==1 and name != '`' else {'`':192,'enter':13,'escape':27,'f1':112}.get(name,0)
        sendkey={'f1':'F1','enter':'Enter','escape':'Escape'}.get(name, name.upper() if 'shift' in bits and len(name)==1 and name != '`' else name)
        for typ in ('rawKeyDown','keyUp'):
            w.call('Input.dispatchKeyEvent',{'type':typ,'key':sendkey,'code':code,'windowsVirtualKeyCode':vk,'nativeVirtualKeyCode':vk,'modifiers':mods})
    if a.action=='browserclose':
        browser=json.load(urllib.request.urlopen(f'http://127.0.0.1:{a.port}/json/version', timeout=CDP_SOCKET_TIMEOUT_SECONDS))
        bw=WS(browser['webSocketDebuggerUrl'])
        bw.send({'id':1,'method':'Browser.close','params':{}})
    elif a.action=='text':
        expr="document.body.innerText"
        print(w.call('Runtime.evaluate',{'expression':expr,'returnByValue':True})['result']['result'].get('value',''))
    elif a.action=='eval':
        print(json.dumps(w.call('Runtime.evaluate',{'expression':a.value,'returnByValue':True,'awaitPromise':True}),indent=2))
    elif a.action=='screenshot':
        result=w.call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})
        with open(a.value, 'wb') as output:
            output.write(base64.b64decode(result['result']['data']))
    elif a.action=='shortcut':
        # comma-separated chords like ctrl+shift+p
        bits=a.value.lower().split('+'); key=bits[-1]; mods=(2 if 'ctrl' in bits else 0)|(1 if 'alt' in bits else 0)|(8 if 'shift' in bits else 0)|(4 if 'meta' in bits else 0)
        code='Key'+key.upper() if len(key)==1 and key.isalpha() else 'Digit'+key if len(key)==1 and key.isdigit() else {'`':'Backquote','f1':'F1','enter':'Enter','escape':'Escape'}.get(key,key)
        vk=ord(key.upper()) if len(key)==1 and key != '`' else {'`':192,'enter':13,'escape':27,'f1':112}.get(key,0)
        # Keep the physical Backquote key identity even with Shift. Electron's
        # accelerator resolver uses code/modifiers for Ctrl+Shift+Backquote.
        sendkey={'f1':'F1','enter':'Enter','escape':'Escape'}.get(key, key.upper() if 'shift' in bits and len(key)==1 and key != '`' else key)
        for typ in ('rawKeyDown','keyUp'): w.call('Input.dispatchKeyEvent',{'type':typ,'key':sendkey,'code':code,'windowsVirtualKeyCode':vk,'nativeVirtualKeyCode':vk,'modifiers':mods})
    elif a.action=='vscodecommand':
        query_text=a.value
        wanted_text=a.value
        if a.value == 'Terminal: Rename the Currently Active Terminal':
            query_text='Terminal: Rename'
            wanted_text='Terminal: Rename...'
        elif a.value == 'File: Close Window':
            # The command palette accepts the qualified command identifier as
            # a query, but renders this built-in action as just `Close Window`.
            query_text='Close Window'
            wanted_text='Close Window'
        key('escape')
        time.sleep(.2)
        def click_hit(expr, missing):
            hit=w.call('Runtime.evaluate',{'expression':expr,'returnByValue':True})['result']['result'].get('value')
            if not hit: raise RuntimeError(missing)
            w.call('Input.dispatchMouseEvent',{'type':'mousePressed','x':hit['x'],'y':hit['y'],'button':'left','buttons':1,'clickCount':1})
            w.call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':hit['x'],'y':hit['y'],'button':'left','buttons':0,'clickCount':1})
        # A hard restart can restore a quick-input widget that was open when
        # the prior process was killed. Start every command from a known state
        # so text is never appended to stale command-palette input.
        key('escape')
        time.sleep(.1)
        key('ctrl+shift+p')
        palette_open = False
        for attempt in range(2):
            for _ in range(15):
                r=w.call('Runtime.evaluate',{'expression':'!!document.querySelector(".quick-input-widget")?.offsetParent','returnByValue':True})
                if r['result']['result'].get('value') is True:
                    palette_open = True
                    break
                time.sleep(.1)
            if palette_open:
                break
            # Some Linux builds do not resolve the synthetic accelerator, while
            # F1 is the platform-independent command-palette binding. Windows
            # continues to use Ctrl+Shift+P on the first attempt.
            key('f1')
        if not palette_open: raise RuntimeError('command palette did not open')
        key('ctrl+a')
        w.call('Input.insertText',{'text':'>'+query_text})
        wanted=json.dumps(wanted_text)
        for _ in range(50):
            expr=f'[...document.querySelectorAll(".quick-input-list .monaco-list-row")].filter(e=>e.offsetParent).some(e=>e.textContent.trim().includes({wanted}))'
            r=w.call('Runtime.evaluate',{'expression':expr,'returnByValue':True})
            if r['result']['result'].get('value') is True: break
            time.sleep(.1)
        else:
            state=w.call('Runtime.evaluate',{'expression':'({value:document.querySelector(".quick-input-widget input")?.value,rows:[...document.querySelectorAll(".quick-input-list .monaco-list-row")].filter(e=>e.offsetParent).slice(0,10).map(e=>e.textContent.trim())})','returnByValue':True})['result']['result'].get('value')
            raise RuntimeError(f'command result did not appear: {state!r}')
        # Locate the matching row through DOM inspection, then activate it with
        # real Chromium mouse input. Never invoke HTMLElement.click(): the
        # acceptance suite must exercise the same GUI event path as the user.
        hit_expr=f'''(()=>{{const rows=[...document.querySelectorAll(".quick-input-list .monaco-list-row")].filter(e=>e.offsetParent&&e.textContent.trim().includes({wanted}));const exact=rows.find(e=>!e.textContent.includes("(Local)")&&!e.textContent.includes("(With Profile)"))||rows[0];if(!exact)return null;const r=exact.getBoundingClientRect();return {{x:r.x+r.width/2,y:r.y+r.height/2,text:exact.textContent.trim()}}}})()'''
        hit=w.call('Runtime.evaluate',{'expression':hit_expr,'returnByValue':True})['result']['result'].get('value')
        if not hit: raise RuntimeError('matching command row disappeared before click')
        w.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':hit['x'],'y':hit['y']})
        w.call('Input.dispatchMouseEvent',{'type':'mousePressed','x':hit['x'],'y':hit['y'],'button':'left','buttons':1,'clickCount':1})
        w.call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':hit['x'],'y':hit['y'],'button':'left','buttons':0,'clickCount':1})
        time.sleep(.3)
    elif a.action=='type': w.call('Input.insertText',{'text':a.value})
    elif a.action in ('clicktext', 'hovertext', 'clickcommand', 'clickselector'):
        val=json.dumps(a.value)
        scope=a.value if a.action == 'clickselector' else ".quick-input-list .monaco-list-row" if a.action == 'clickcommand' else "*"
        match=f"x.textContent.trim().includes({val})" if a.action == 'clickcommand' else f"(x.textContent.trim()==={val}||x.getAttribute('aria-label')==={val})"
        if a.action == 'clickselector': match='true'
        expr=f"(()=>{{const e=[...document.querySelectorAll('{scope}')].filter(x=>({match})&&x.offsetParent).sort((a,b)=>a.getBoundingClientRect().width-b.getBoundingClientRect().width)[0];if(!e)return null;const r=e.getBoundingClientRect();return {{x:r.x+r.width/2,y:r.y+r.height/2,tag:e.tagName,cls:e.className}}}})()"
        hit=w.call('Runtime.evaluate',{'expression':expr,'returnByValue':True})['result']['result'].get('value')
        if not hit: raise RuntimeError('text not found')
        if a.action == 'hovertext':
            w.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':hit['x'],'y':hit['y']})
        else:
            w.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':hit['x'],'y':hit['y']})
            w.call('Input.dispatchMouseEvent',{'type':'mousePressed','x':hit['x'],'y':hit['y'],'button':'left','buttons':1,'clickCount':1})
            w.call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':hit['x'],'y':hit['y'],'button':'left','buttons':0,'clickCount':1})
        print(json.dumps(hit))
    elif a.action=='drag':
        x1,y1,x2,y2=(float(v) for v in a.value.split(','))
        w.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':x1,'y':y1})
        w.call('Input.dispatchMouseEvent',{'type':'mousePressed','x':x1,'y':y1,'button':'left','buttons':1,'clickCount':1})
        # Chromium/Monaco's native DnD gesture recognizer needs observable time
        # between press, threshold crossing and drop. A zero-delay event burst
        # is intermittently treated as a click on a remote Windows renderer.
        time.sleep(.08)
        for i in range(1,31):
            x=x1+(x2-x1)*i/30; y=y1+(y2-y1)*i/30
            w.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':x,'y':y,'button':'left','buttons':1})
            time.sleep(.015)
        time.sleep(.12)
        w.call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':x2,'y':y2,'button':'left','buttons':0,'clickCount':1})

if __name__=='__main__':main()
