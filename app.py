import os,json,hmac,time,threading,base64,hashlib
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
ROOT=Path(__file__).parent
PUB=ROOT/'public'
DATA=Path(os.environ.get('FLAGS_DATA','/data'))
DATA.mkdir(parents=True,exist_ok=True)
VERSION=(ROOT/'VERSION').read_text().strip()
FIELDS=['native','language','sample','capital','currency','cities','industry','exports','imports']
DEFAULT={'1':['capital'],'2':['native','language','sample','capital','currency'],'3':FIELDS}
LOCK=threading.Lock()
ATTEMPTS=[]
def settings():
    p=DATA/'levels.json'
    return json.loads(p.read_text()) if p.exists() else DEFAULT
def verify(auth):
    try:
        typ,b64=auth.split(' ',1)
        if typ.lower()!='basic':return False
        user,pwd=base64.b64decode(b64,validate=True).decode().split(':',1)
        salt,expected=os.environ['FLAGS_ADMIN_HASH'].split(':')
        actual=hashlib.scrypt(pwd.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
        return hmac.compare_digest(user,'superadmin') and hmac.compare_digest(actual,expected)
    except (ValueError,KeyError,UnicodeError):return False
class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,mime='application/json'):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)))
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'")
        self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/health':return self.send(200,{'status':'ok','version':VERSION})
        if path=='/api/config':return self.send(200,{'version':VERSION,'levels':settings(),'fields':FIELDS})
        if path=='/api/countries':return self.send(200,(PUB/'countries.json').read_bytes())
        if path=='/':path='/index.html'
        p=(PUB/path.lstrip('/')).resolve()
        if not p.is_relative_to(PUB.resolve()) or not p.is_file():return self.send(404,{'error':'not found'})
        mime={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.json':'application/json','.webmanifest':'application/manifest+json','.png':'image/png'}.get(p.suffix)
        if not mime:return self.send(404,{'error':'not found'})
        self.send(200,p.read_bytes(),mime)
    def do_POST(self):
        if self.path!='/api/admin/levels':return self.send(404,{'error':'not found'})
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'json required'})
        origin=self.headers.get('Origin')
        if origin and urlsplit(origin).netloc!=self.headers.get('Host'):return self.send(403,{'error':'origin'})
        with LOCK:
            now=time.monotonic();ATTEMPTS[:]=[t for t in ATTEMPTS if now-t<60]
            if len(ATTEMPTS)>=8:return self.send(429,{'error':'try later'})
            if not verify(self.headers.get('Authorization','')):
                ATTEMPTS.append(now);return self.send(401,{'error':'invalid credentials'})
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=4096:raise ValueError()
                value=json.loads(self.rfile.read(n))
                if not isinstance(value,dict) or set(value)!=set(DEFAULT) or any(not isinstance(v,list) or any(not isinstance(x,str) or x not in FIELDS for x in v) or len(v)!=len(set(v)) for v in value.values()):raise ValueError()
                tmp=DATA/'levels.tmp';tmp.write_text(json.dumps(value));tmp.replace(DATA/'levels.json')
            except (ValueError,TypeError):return self.send(400,{'error':'invalid settings'})
        return self.send(200,{'levels':value})
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',8000),Handler).serve_forever()
