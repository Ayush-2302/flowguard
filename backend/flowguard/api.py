from __future__ import annotations
import hashlib, hmac, json, os, sqlite3, time, uuid
from pathlib import Path
from contextlib import contextmanager
from typing import Any
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StrictBool

DB_PATH=Path(os.getenv('FLOWGUARD_DB',str(Path(__file__).resolve().parent/'flowguard.sqlite3')))
WORKSPACE='demo'
TOKEN=os.getenv('FLOWGUARD_ADMIN_TOKEN','local-demo-token-change-me')
MAX_ATTEMPTS=4
app=FastAPI(title='FlowGuard API',version='0.1.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['GET','POST'],allow_headers=['Authorization','Content-Type','Idempotency-Key','X-FlowGuard-Signature'])
@contextmanager
def conn():
 DB_PATH.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB_PATH,timeout=10,isolation_level=None); c.row_factory=sqlite3.Row
 try: yield c
 finally: c.close()
def init():
 with conn() as c:
  c.execute('PRAGMA journal_mode=WAL')
  c.executescript('''CREATE TABLE IF NOT EXISTS workflows(id TEXT PRIMARY KEY,workspace TEXT NOT NULL,name TEXT NOT NULL,trigger_name TEXT NOT NULL,secret TEXT NOT NULL,created_at REAL NOT NULL);
  CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,workspace TEXT NOT NULL,workflow_id TEXT NOT NULL,idem_key TEXT NOT NULL,source TEXT NOT NULL,payload TEXT NOT NULL,status TEXT NOT NULL,attempts INTEGER NOT NULL DEFAULT 0,created_at REAL NOT NULL,updated_at REAL NOT NULL,error TEXT,replay_approved_by TEXT,UNIQUE(workspace,idem_key));
  CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,event_id TEXT NOT NULL,attempt_no INTEGER NOT NULL,started_at REAL NOT NULL,finished_at REAL NOT NULL,outcome TEXT NOT NULL,detail TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,workspace TEXT NOT NULL,event_id TEXT NOT NULL,actor TEXT NOT NULL,action TEXT NOT NULL,created_at REAL NOT NULL);''')
@app.on_event('startup')
def startup(): init()
def auth(value):
 if not value or not hmac.compare_digest(value.encode(), f'Bearer {TOKEN}'.encode()): raise HTTPException(401,'Valid FlowGuard bearer token required')
def clean(row):
 d=dict(row)
 # Raw webhook bodies and idempotency keys are private.
 d.pop('payload', None)
 d.pop('idem_key', None)
 return d
class WorkflowIn(BaseModel):
 name:str=Field(min_length=2,max_length=100); trigger:str=Field(min_length=2,max_length=120); workspace:str=Field(default='demo',min_length=1,max_length=64)
class EventIn(BaseModel):
 source:str=Field(min_length=1,max_length=120); payload:dict[str,Any]; simulate:str|None=Field(default=None,pattern='^(success|rate_limit|timeout|server_error|permanent_error)$')
class ReplayIn(BaseModel):
 approve:StrictBool
 simulate_recovery:StrictBool=False
class WorkerIn(BaseModel): event_id:str|None=None
@app.get('/health')
def health(): return {'ok':True,'service':'flowguard-api','storage':'sqlite'}
@app.get('/api/workflows')
def list_workflows(authorization:str|None=Header(default=None)):
 auth(authorization)
 with conn() as c: return [dict(r) for r in c.execute('SELECT id,workspace,name,trigger_name,created_at FROM workflows WHERE workspace=? ORDER BY created_at',(WORKSPACE,))]
@app.post('/api/workflows',status_code=201)
def create_workflow(body:WorkflowIn,authorization:str|None=Header(default=None)):
 auth(authorization)
 if body.workspace != WORKSPACE: raise HTTPException(403,'Workspace access denied')
 wid='wf_'+uuid.uuid4().hex[:10]; secret=uuid.uuid4().hex+uuid.uuid4().hex; now=time.time()
 with conn() as c: c.execute('INSERT INTO workflows VALUES(?,?,?,?,?,?)',(wid,body.workspace,body.name,body.trigger,secret,now))
 return {'id':wid,'workspace':body.workspace,'name':body.name,'trigger_name':body.trigger,'signing_secret':secret,'created_at':now}
@app.post('/api/webhooks/{workflow_id}/events',status_code=202)
async def ingest(workflow_id:str,request:Request,idempotency_key:str|None=Header(default=None,alias='Idempotency-Key'),signature:str|None=Header(default=None,alias='X-FlowGuard-Signature')):
 if request.headers.get('content-type','').split(';')[0].strip().lower() != 'application/json':
  raise HTTPException(415,'JSON content type required')
 raw=bytearray()
 async for chunk in request.stream():
  raw.extend(chunk)
  if len(raw)>256000: raise HTTPException(413,'Payload exceeds 256 KB')
 try: event=EventIn.model_validate_json(raw)
 except ValueError as e: raise HTTPException(422,'Invalid payload') from e
 if not idempotency_key or not idempotency_key.strip() or len(idempotency_key)>200: raise HTTPException(400,'Idempotency-Key required')
 with conn() as c:
  c.execute('BEGIN IMMEDIATE')
  wf=c.execute('SELECT * FROM workflows WHERE id=? AND workspace=?',(workflow_id,WORKSPACE)).fetchone()
  if not wf: raise HTTPException(404,'Workflow not found')
  expected=hmac.new(wf['secret'].encode(),raw,hashlib.sha256).hexdigest()
  if not signature or not hmac.compare_digest(signature.encode(),f'sha256={expected}'.encode()): raise HTTPException(401,'Invalid signature')
  old=c.execute('SELECT id,status,workflow_id FROM events WHERE workspace=? AND idem_key=?',(wf['workspace'],idempotency_key)).fetchone()
  if old:
   if old['workflow_id'] != workflow_id: raise HTTPException(409,'Idempotency key already used for another workflow')
   return {'id':old['id'],'status':old['status'],'duplicate':True}
  eid='evt_'+uuid.uuid4().hex[:12]; now=time.time()
  c.execute("INSERT INTO events(id,workspace,workflow_id,idem_key,source,payload,status,attempts,created_at,updated_at) VALUES(?,?,?,?,?,?,'queued',0,?,?)",(eid,wf['workspace'],workflow_id,idempotency_key,event.source,json.dumps({'simulate': event.simulate}),now,now))
  c.execute('COMMIT')
  return {'id':eid,'status':'queued','duplicate':False}
@app.post('/api/demo/bootstrap')
def bootstrap(authorization:str|None=Header(default=None)):
 auth(authorization); defaults=[('Stripe payment handler','stripe.invoice.paid'),('CRM contact sync','contact.updated'),('Slack alert delivery','monitor.alert')]
 with conn() as c:
  c.execute('BEGIN IMMEDIATE')
  for name,trigger in defaults:
   if not c.execute("SELECT 1 FROM workflows WHERE workspace='demo' AND name=?",(name,)).fetchone(): c.execute('INSERT INTO workflows VALUES(?,?,?,?,?,?)',('wf_'+uuid.uuid4().hex[:10],'demo',name,trigger,uuid.uuid4().hex+uuid.uuid4().hex,time.time()))
  c.execute('COMMIT')
  return [dict(r) for r in c.execute("SELECT id,workspace,name,trigger_name,created_at FROM workflows WHERE workspace='demo'")]
@app.post('/api/demo/simulate')
def simulate(scenario:str='permanent_error',workflow_id:str|None=None,authorization:str|None=Header(default=None)):
 auth(authorization)
 if scenario not in {'success','rate_limit','timeout','server_error','permanent_error'}: raise HTTPException(422,'Unknown failure scenario')
 with conn() as c:
  wf=c.execute("SELECT * FROM workflows WHERE workspace=? AND (? IS NULL OR id=?) ORDER BY created_at LIMIT 1",(WORKSPACE,workflow_id,workflow_id)).fetchone()
  if not wf: raise HTTPException(404 if workflow_id else 409,'Workflow not found' if workflow_id else 'Bootstrap demo workflows first')
  eid='evt_'+uuid.uuid4().hex[:12]; now=time.time(); data={'source':wf['trigger_name'],'payload':{'demo':True},'simulate':scenario}
  c.execute("INSERT INTO events(id,workspace,workflow_id,idem_key,source,payload,status,attempts,created_at,updated_at) VALUES(?,?,?,?,?,?,'queued',0,?,?)",(eid,'demo',wf['id'],'demo:'+uuid.uuid4().hex,wf['trigger_name'],json.dumps(data),now,now))
  return {'id':eid,'status':'queued'}
@app.post('/api/worker/run')
def worker(body:WorkerIn,authorization:str|None=Header(default=None)):
 auth(authorization)
 with conn() as c:
  c.execute('BEGIN IMMEDIATE'); row=c.execute("SELECT * FROM events WHERE workspace=? AND status IN ('queued','retrying') AND (? IS NULL OR id=?) ORDER BY created_at LIMIT 1",(WORKSPACE,body.event_id,body.event_id)).fetchone()
  if not row: c.execute('COMMIT'); return {'processed':False}
  now=time.time(); attempt=row['attempts']+1; data=json.loads(row['payload']); scenario=data.get('simulate'); failed=scenario=='permanent_error' or (scenario in {'rate_limit','timeout','server_error'} and attempt<2)
  detail={'rate_limit':'HTTP 429 · simulated rate limit','timeout':'Simulated connection timeout','server_error':'HTTP 503 · simulated outage','permanent_error':'HTTP 400 · simulated permanent failure'}.get(scenario,'HTTP 200 · simulated delivery')
  if not failed: detail='HTTP 200 - simulated delivery'
  status='dead_lettered' if failed and (attempt>=MAX_ATTEMPTS or row['replay_approved_by']) else ('retrying' if failed else 'succeeded')
  c.execute("UPDATE events SET status=?,attempts=?,updated_at=?,error=? WHERE id=? AND workspace=?",(status,attempt,time.time(),detail if failed else None,row['id'],WORKSPACE))
  c.execute('INSERT INTO attempts(event_id,attempt_no,started_at,finished_at,outcome,detail) VALUES(?,?,?,?,?,?)',(row['id'],attempt,now,time.time(),status,detail)); c.execute('COMMIT')
  return {'processed':True,'id':row['id'],'status':status,'attempt':attempt,'detail':detail}
@app.get('/api/executions')
def executions(authorization:str|None=Header(default=None)):
 auth(authorization)
 with conn() as c: return [clean(r) for r in c.execute('SELECT e.*,w.name AS workflow FROM events e JOIN workflows w ON w.id=e.workflow_id AND w.workspace=e.workspace WHERE e.workspace=? ORDER BY e.created_at DESC LIMIT 500',(WORKSPACE,))]
@app.get('/api/executions/{event_id}')
def execution(event_id:str,authorization:str|None=Header(default=None)):
 auth(authorization)
 with conn() as c:
  event=c.execute('SELECT e.*,w.name AS workflow FROM events e JOIN workflows w ON w.id=e.workflow_id AND w.workspace=e.workspace WHERE e.id=? AND e.workspace=?',(event_id,WORKSPACE)).fetchone()
  if not event: raise HTTPException(404,'Execution not found')
  return {'event':clean(event),'attempts':[dict(r) for r in c.execute('SELECT attempt_no,started_at,finished_at,outcome,detail FROM attempts WHERE event_id=? ORDER BY attempt_no',(event_id,))]}
@app.post('/api/executions/{event_id}/replay')
def replay(event_id:str,body:ReplayIn,authorization:str|None=Header(default=None)):
 auth(authorization)
 if body.approve is not True: raise HTTPException(400,'Explicit approval required')
 with conn() as c:
  c.execute('BEGIN IMMEDIATE'); e=c.execute('SELECT * FROM events WHERE id=? AND workspace=?',(event_id,WORKSPACE)).fetchone()
  if not e: c.execute('ROLLBACK'); raise HTTPException(404,'Execution not found')
  if e['status'] not in ('dead_lettered','failed'): c.execute('ROLLBACK'); raise HTTPException(409,'Execution is not failed')
  if e['replay_approved_by']: raise HTTPException(409,'Replay already approved for this execution')
  now=time.time()
  action='replay_approved'
  if body.simulate_recovery:
   # Explicit demo-only recovery changes the simulated outcome, preserving prior attempt history.
   data=json.loads(e['payload'])
   data['simulate']='success'
   c.execute('UPDATE events SET payload=? WHERE id=? AND workspace=?',(json.dumps(data),event_id,WORKSPACE))
   action='replay_approved_after_simulated_recovery'
  c.execute("UPDATE events SET status='queued',updated_at=?,error=NULL,replay_approved_by='demo-operator' WHERE id=? AND workspace=?",(now,event_id,WORKSPACE))
  c.execute('INSERT INTO audit(workspace,event_id,actor,action,created_at) VALUES(?,?,?,?,?)',(e['workspace'],event_id,'demo-operator',action,now))
  c.execute('COMMIT')
  return {'id':event_id,'status':'queued','audit_recorded':True}
@app.get('/api/audit')
def audit(authorization:str|None=Header(default=None)):
 auth(authorization)
 with conn() as c: return [dict(r) for r in c.execute('SELECT * FROM audit WHERE workspace=? ORDER BY created_at DESC LIMIT 500',(WORKSPACE,))]

# The release archive includes the compiled dashboard beside the API.
# Mount it last so API routes retain precedence.
web_dir = Path(__file__).resolve().parent / 'web'
if web_dir.is_dir():
 app.mount('/', StaticFiles(directory=web_dir, html=True), name='dashboard')
