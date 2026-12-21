"""Baidu Netdisk directory OAuth. Never print request URLs or raw exceptions."""
import os,sys,time,secrets,getpass,json,webbrowser,re,warnings
from urllib.parse import urlsplit,urlencode,parse_qs
from urllib.request import Request,HTTPRedirectHandler,build_opener
from urllib.error import HTTPError,URLError
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import PurePosixPath
base='https://pan.baidu.com'
host='127.0.0.1:8787'
uri='http://'+host+'/oauth/callback'
service='baidu-pan-save-v1'
class Stop(Exception): pass
def check(url):
    u=urlsplit(url)
    if u.scheme!='https' or u.username is not None or u.port not in (None,443) or not (u.hostname or '').endswith(('.baidu.com','.baidupcs.com','.bcebos.com')):
        raise Stop('下载域名或协议不在允许范围。')
    return url
class Redirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,h,url):
        raise Stop('拒绝凭证接口跳转。')

last=0
def read(url,limit,part=False):
    global last
    for attempt in range(4):
        time.sleep(max(0,last+1.6-time.monotonic()))
        last=time.monotonic()
        hdr={'User-Agent':'PanSave/1.0 pan.baidu.com','Accept-Encoding':'identity'}
        if part:hdr['Range']='bytes=0-65535'
        try:
            with build_opener(Redirect()).open(Request(check(url),headers=hdr),timeout=35) as r:
                if part and (r.status!=206 or not r.headers.get('Content-Range','').lower().startswith('bytes 0-')):return b''
                data=r.read(limit if part else limit+1)
                return data if len(data)<=limit else b''
        except HTTPError as err:
            if err.code not in (429,500,502,503,504):raise Stop('HTTP %s，请核对授权、路径与应用权限。'%err.code) from None
            pause=err.headers.get('Retry-After','')
            if pause and (not pause.isdigit() or int(pause)>120):raise Stop('平台要求稍后重试，已暂停。')
            time.sleep(max(int(pause or 0),3*2**attempt))
        except (TimeoutError,URLError,ConnectionError):time.sleep(3*2**attempt)
    raise Stop('连接或频控重试耗尽，请稍后再试。')
def api(path,**params):
    obj=json.loads(read(base+path+'?'+urlencode(params),4194304))
    code=str(obj.get('errno') or obj.get('error_code') or obj.get('error') or 0)
    if code!='0':
        if not re.fullmatch('-?[0-9]{1,9}',code):code='OAuth'
        raise Stop('百度返回 '+code+'，检查目录权限、应用设置或重新登录。')
    return obj
def vault():
    import keyring
    backend=keyring.get_keyring()
    if type(backend).__module__ not in ('keyring.backends.macOS','keyring.backends.Windows','keyring.backends.SecretService'):
        raise Stop('未识别到支持的系统凭据库。可用 --once 在个人终端单次授权。')
    return backend
def login():
    if not sys.stdin.isatty():
        raise Stop('请在本人电脑的交互式终端运行此命令，不要把密钥发给助手。')
    with warnings.catch_warnings():
        warnings.simplefilter('error',getpass.GetPassWarning)
        ak=getpass.getpass('AppKey (AK)，输入不回显：').strip()
        sk=getpass.getpass('SecretKey (SK)，输入不回显：').strip()
    if not ak or not sk:raise Stop('没有填写完整。')
    state=secrets.token_urlsafe(32)
    target=base+'/union/oauth/authorize?'+urlencode(dict(client_id=ak,redirect_uri=uri,state=state,show_dir=1))
    result=[]
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup();self.connection.settimeout(5)
        def log_message(self,*args):pass
        def do_GET(self):
            u=urlsplit(self.path);q=parse_qs(u.query)
            if self.headers.get('Host')!=host:return self.send_error(403)
            if u.path=='/start':
                self.send_response(302);self.send_header('Location',target)
            elif u.path=='/oauth/callback' and q.get('state')==[state]:
                result.append(q.get('code',[''])[0]);self.send_response(200)
            else:return self.send_error(403)
            self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer')
            self.end_headers();self.wfile.write(b'Return to your terminal. You may close this tab.')
    class Local(HTTPServer):
        def handle_error(self,*args):pass
    with Local(('127.0.0.1',8787),Handler) as server:
        server.timeout=1;start='http://'+host+'/start'
        print('请选择指定目录，仅需应用专属文件夹，15 分钟内完成。如未弹窗，请打开 '+start,flush=True)
        webbrowser.open(start)
        until=time.monotonic()+900
        while not result and time.monotonic()<until:server.handle_request()
    if not result or not result[0]:raise Stop('未授权或已超时。')
    obj=api('/xpan/oauth/get',method='token',client_id=ak,client_secret=sk,code=result[0],redirect_uri=uri)
    info=obj.get('data') or obj
    if not info.get('access_token'):raise Stop('未取得令牌，检查应用和回调。')
    return dict(token=info['access_token'],expires=time.time()+int(info.get('expires_in') or 86400)-60)
def session(action,app=None):
    v=vault()
    if action=='login':
        v.set_password(service,'active',json.dumps(dict(login(),app=app)))
        print('授权已保存到系统凭据库。');return
    value=v.get_password(service,'active')
    if action=='logout':
        if value:v.delete_password(service,'active')
        print('已清除本机令牌。撤销网盘授权请到百度账户管理操作。');return
    if not value or json.loads(value)['expires']<=time.time():raise Stop('请先运行 login 或使用 --once。')
    return json.loads(value)
