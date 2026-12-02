import os, threading, uuid
from pathlib import Path
import pytest, requests
from playwright.sync_api import sync_playwright
from app.server import create_server

@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        opts={'headless':True}
        if os.getenv('CHROMIUM_PATH'): opts['executable_path']=os.environ['CHROMIUM_PATH']
        b=p.chromium.launch(**opts); yield b; b.close()

@pytest.fixture
def server(tmp_path):
    db=tmp_path/'lab.db'; srv=create_server(db)
    thread=threading.Thread(target=lambda:srv.serve_forever(poll_interval=.05),daemon=True);thread.start()
    yield f'http://127.0.0.1:{srv.server_port}',db
    srv.shutdown();srv.server_close();thread.join(timeout=5)

@pytest.fixture
def credentials(server):
    user={'username':'qa_'+uuid.uuid4().hex[:12],'password':'practice-password-123'}
    r=requests.post(server[0]+'/api/auth/register',json=user,timeout=5);assert r.status_code==201,r.text
    return user

@pytest.fixture
def api(server,credentials):
    with requests.Session() as s:
        r=s.post(server[0]+'/api/auth/login',json=credentials,timeout=5);assert r.status_code==200
        s.headers['Authorization']='Bearer '+r.json()['token']
        yield lambda method,path,**kw:s.request(method,server[0]+'/api'+path,timeout=5,**kw)

@pytest.fixture
def page(browser,server,request):
    ctx=browser.new_context(viewport={'width':1280,'height':900});ctx.tracing.start(screenshots=True,snapshots=True,sources=True)
    p=ctx.new_page();p.goto(server[0]);p.wait_for_selector('body[data-ready=true]');yield p
    if getattr(request.node,'rep_call',None) and request.node.rep_call.failed:
        dest=Path(os.environ.get('QA_ARTIFACTS','artifacts/python'));dest.mkdir(parents=True,exist_ok=True)
        name=request.node.name.replace('[','_').replace(']','_');p.screenshot(path=str(dest/(name+'.png')),full_page=True);ctx.tracing.stop(path=str(dest/(name+'.zip')))
    else:ctx.tracing.stop()
    ctx.close()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    outcome=yield;rep=outcome.get_result();setattr(item,'rep_'+rep.when,rep)

@pytest.fixture
def signed(page,credentials):
    from tests.python.pages import Workspace
    w=Workspace(page);w.login(**credentials);return w
