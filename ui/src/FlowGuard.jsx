import { useEffect, useMemo, useState } from 'react';
import { api } from './api/flowguard.js';
import './flowguard.css';

function Icon({ name, size = 18 }) { const paths = { grid: <><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></>, activity: <><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></>, bolt: <path d="m13 2-3 8h8L11 22l2-9H6l7-11z"/>, settings: <><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1.4 1.1-1.4 2.4-1.7-.6a8 8 0 0 1-1.8 1l-.3 1.8h-2.8l-.3-1.8a8 8 0 0 1-1.8-1l-1.7.6-1.4-2.4L7.1 15a8 8 0 0 1 0-2l-1.4-1.1 1.4-2.4 1.7.6a8 8 0 0 1 1.8-1l.3-1.8h2.8l.3 1.8a8 8 0 0 1 1.8 1l1.7-.6 1.4 2.4-1.4 1.1a8 8 0 0 1-.1 2z"/></>, search: <><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></>, arrow: <><path d="M7 17 17 7M7 7h10v10"/></>, replay: <><path d="M3 12a9 9 0 1 0 2.6-6.4L3 8"/><path d="M3 3v5h5"/></> }; return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>; }
function Pill({ status }) { return <span className={`pill ${status.toLowerCase().replaceAll(' ', '-')}`}><i/>{status}</span>; }
const statuses = { queued: 'Queued', retrying: 'Retrying', succeeded: 'Succeeded', dead_lettered: 'Dead lettered', failed: 'Failed' };
const scenarios = { permanent_error: 'Permanent failure (400)', server_error: 'Server error (503)', rate_limit: 'Rate limit (429)', timeout: 'Timeout', success: 'Successful delivery' };
const formatTime = (value) => new Date(value * 1000).toLocaleString();
const isFailed = (event) => ['dead_lettered', 'failed'].includes(event.status);
const isPending = (event) => ['queued', 'retrying'].includes(event.status);

export default function FlowGuard() {
  const [events, setEvents] = useState([]);
  const [workflows, setWorkflows] = useState([]);
  const [audit, setAudit] = useState([]);
  const [workflowId, setWorkflowId] = useState('');
  const [simulateRecovery, setSimulateRecovery] = useState(false);
  const [apiReady, setApiReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [selected, setSelected] = useState(null);
  const [query, setQuery] = useState('');
  const [filter, setFilter] = useState('all');
  const [scenario, setScenario] = useState('permanent_error');
  const [toast, setToast] = useState('');
  const [registration, setRegistration] = useState(null);

  async function refresh() {
    const [rows, registered, auditRows] = await Promise.all([api('/api/executions'), api('/api/workflows'), api('/api/audit')]);
    setEvents(rows);
    setWorkflows(registered);
    setAudit(auditRows);
    setApiReady(true);
  }

  useEffect(() => {
    api('/api/demo/bootstrap', { method: 'POST' })
      .then(refresh)
      .catch(() => setApiReady(false));
  }, []);

  async function perform(action) {
    setBusy(true);
    setToast('');
    try {
      await action();
      await refresh();
    } catch (error) {
      setToast(error.message);
      await refresh().catch(() => setApiReady(false));
    } finally {
      setBusy(false);
    }
  }

  const simulate = () => perform(async () => {
    const params = new URLSearchParams({ scenario });
    if (workflowId) params.set('workflow_id', workflowId);
    const event = await api('/api/demo/simulate?' + params, { method: 'POST' });
    let result;
    for (let i = 0; i < 4; i += 1) {
      result = await api('/api/worker/run', { method: 'POST', body: JSON.stringify({ event_id: event.id }) });
      if (result.status !== 'retrying') break;
    }
    setToast('Simulation completed: ' + (statuses[result.status] || 'No queued event'));
  });

  const inspect = async (event) => {
    try {
      setSelected(await api('/api/executions/' + event.id));
      setSimulateRecovery(false);
    } catch (error) {
      setToast(error.message);
    }
  };

  const replay = (event) => {
    if (!window.confirm('Approve one simulated replay attempt for ' + event.id + '?')) return;
    perform(async () => {
      await api('/api/executions/' + event.id + '/replay', { method: 'POST', body: JSON.stringify({ approve: true, simulate_recovery: simulateRecovery }) });
      await api('/api/worker/run', { method: 'POST', body: JSON.stringify({ event_id: event.id }) });
      await inspect(event);
      setToast('Replay approval recorded in the audit log.');
    });
  };

  const register = (formEvent) => {
    formEvent.preventDefault();
    const data = new FormData(formEvent.currentTarget);
    perform(async () => {
      const workflow = await api('/api/workflows', { method: 'POST', body: JSON.stringify({ name: data.get('name'), trigger: data.get('trigger') }) });
      setRegistration(workflow);
      setToast('Workflow registered.');
    });
  };

  const sendSignedTest = () => perform(async () => {
    const encoder = new TextEncoder();
    const body = JSON.stringify({ source: registration.trigger_name, payload: { demo: true }, simulate: 'success' });
    const key = await crypto.subtle.importKey('raw', encoder.encode(registration.signing_secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
    const bytes = new Uint8Array(await crypto.subtle.sign('HMAC', key, encoder.encode(body)));
    const signature = Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('');
    const headers = { 'Idempotency-Key': crypto.randomUUID(), 'X-FlowGuard-Signature': 'sha256=' + signature };
    const path = '/api/webhooks/' + registration.id + '/events';
    const first = await api(path, { method: 'POST', body, headers });
    const duplicate = await api(path, { method: 'POST', body, headers });
    if (!duplicate.duplicate || duplicate.id !== first.id) throw new Error('Duplicate delivery was not suppressed.');
    await api('/api/worker/run', { method: 'POST', body: JSON.stringify({ event_id: first.id }) });
    setRegistration(null);
    setToast('Signed webhook accepted; duplicate suppressed; execution recorded.');
    await inspect(first);
  });

  const filtered = useMemo(() => events.filter(event =>
    (filter === 'all' || filter === event.status || (filter === 'failed' && isFailed(event))) &&
    [event.id, event.workflow, event.source, statuses[event.status]].join(' ').toLowerCase().includes(query.toLowerCase())
  ), [events, query, filter]);

  const succeeded = events.filter(e => e.status === 'succeeded').length;
  const failed = events.filter(isFailed).length;
  const pending = events.filter(isPending).length;
  const rate = succeeded + failed ? (100 * succeeded / (succeeded + failed)).toFixed(1) + '%' : '-';
  const event = selected?.event;

  return (
    <div className="fg-shell">
      <aside className="fg-sidebar">
        <a className="fg-brand" href="#overview"><span className="brand-mark"><Icon name="activity" size={20}/></span><span>flowguard<small>WORKFLOW RELIABILITY</small></span></a>
        <div className="workspace"><span className="workspace-avatar">D</span><span><b>Demo workspace</b><small>Local simulator</small></span></div>
        <div className="nav-label">WORKSPACE</div>
        <nav>
          <a className="nav-active" href="#overview"><Icon name="grid"/>Overview</a>
          <a href="#executions"><Icon name="activity"/>Executions<span className="nav-count">{events.length}</span></a>
          <a href="#workflows"><Icon name="bolt"/>Workflows</a>
          <a href="#audit"><Icon name="activity"/>Audit log<span className="nav-count">{audit.length}</span></a>
        </nav>
        <div className="sidebar-bottom"><div className="profile"><div className="profile-avatar">DO</div><span><b>Demo operator</b><small>Shared local identity</small></span></div></div>
      </aside>
      <main className="fg-main" id="overview">
        <header className="topbar"><div className="crumb">Workspace / Overview</div><div className="top-actions"><span className="demo-label"><i/> {apiReady ? 'API connected' : 'API unavailable'}</span><button className="button-secondary" disabled={busy} onClick={() => perform(async () => { await api('/api/demo/bootstrap', { method: 'POST' }); })}>Refresh</button></div></header>
        <div className="page">
          <div className="page-heading"><div><div className="eyebrow">LOCAL DEMO</div><h1>Workflow overview</h1><p>Inspect recorded events and safely rehearse recovery.</p></div>
            <div className="demo-controls"><select aria-label="Simulation workflow" value={workflowId} onChange={e => setWorkflowId(e.target.value)}><option value="">First workflow</option>{workflows.map(w => <option key={w.id} value={w.id}>{w.name}</option>)}</select><select aria-label="Simulation scenario" value={scenario} onChange={e => setScenario(e.target.value)}>{Object.entries(scenarios).map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select><button className="button-primary" disabled={!apiReady || busy} onClick={simulate}>Run simulation</button></div>
          </div>
          {!apiReady && <div className="connection-warning" role="status">Start the local FlowGuard API on port 8000, then select Refresh.</div>}
          <section className="stats">
            {[['Recorded executions', events.length, 'Latest 500 events'], ['Success rate', rate, 'Completed executions'], ['Needs attention', failed, 'Dead-lettered or failed'], ['Pending', pending, 'Queued or retrying']].map(([label, value, description]) => <article key={label}><div className="stat-title">{label}<span className="stat-icon"><Icon name="activity"/></span></div><b>{value}</b><small>{description}</small></article>)}
          </section>
          <div className="content-grid">
            <section className="panel execution-panel" id="executions">
              <div className="panel-heading"><div><h2>Recent executions</h2><p>Inspect execution history and attempts.</p></div><button className="button-secondary" disabled={busy || !apiReady || !pending} onClick={() => perform(async () => { await api('/api/worker/run', { method: 'POST', body: '{}' }); })}>Process next</button></div>
              <div className="table-toolbar"><label className="search-box"><Icon name="search" size={17}/><input aria-label="Search executions" value={query} onChange={e => setQuery(e.target.value)} placeholder="Search events..."/></label><select className="filter-button" aria-label="Execution status" value={filter} onChange={e => setFilter(e.target.value)}><option value="all">All statuses</option><option value="failed">Failed / dead lettered</option><option value="succeeded">Succeeded</option><option value="queued">Queued</option><option value="retrying">Retrying</option></select></div>
              <div className="table-wrap"><table><thead><tr><th>WORKFLOW / EVENT</th><th>STATUS</th><th>ATTEMPTS</th><th>LAST ACTIVITY</th><th>DETAILS</th></tr></thead><tbody>
                {filtered.map(row => <tr key={row.id}><td><b>{row.workflow}</b><small>{row.source} / <code>{row.id}</code></small></td><td><Pill status={statuses[row.status] || row.status}/></td><td>{row.attempts}</td><td>{formatTime(row.updated_at)}</td><td><button className="button-secondary inspect-button" aria-label={'Inspect ' + row.id} onClick={() => inspect(row)}>Inspect</button></td></tr>)}
              </tbody></table>{!filtered.length && <div className="empty">{events.length ? 'No executions match your filters.' : 'Run a simulation to create your first execution.'}</div>}</div>
            </section>
            <section className="panel health-panel"><div className="panel-heading"><div><h2>Execution health</h2><p>Recent recorded outcomes</p></div></div>
              <div className="outcomes">{[['Succeeded', succeeded, 'green'], ['Failed / dead lettered', failed, 'orange'], ['Pending', pending, 'purple']].map(([label, count, color]) => <div key={label}><span>{label} <b>{count}</b></span><div className="outcome-track"><div className={color} style={{ width: (events.length ? count / events.length * 100 : 0) + '%' }}/></div></div>)}</div>
              <div className="incident-callout"><span className="callout-icon">!</span><span><b>{failed ? failed + ' execution(s) need attention' : 'No recorded failures'}</b><small>Replay requires explicit approval.</small></span><button onClick={() => { setFilter('failed'); setQuery(''); document.getElementById('executions')?.scrollIntoView({ behavior: 'smooth' }); }}>Review <Icon name="arrow" size={14}/></button></div>
            </section>
          </div>
          <section className="panel workflows-panel" id="workflows">
            <div className="panel-heading"><div><h2>Registered workflows</h2><p>Local webhook registrations.</p></div><button className="button-primary" disabled={!apiReady || busy} onClick={() => setRegistration({})}>+ New workflow</button></div>
            <div className="workflow-list">{workflows.map(w => {
              const rows = events.filter(e => e.workflow_id === w.id);
              const errors = rows.filter(isFailed).length;
              const successes = rows.filter(e => e.status === 'succeeded').length;
              return <article className="workflow-row" key={w.id}><div className="workflow-icon"><Icon name="bolt"/></div><div className="workflow-info"><b>{w.name}</b><small>{w.trigger_name} / {w.id}</small></div><div className="workflow-health"><Pill status={errors ? 'Needs attention' : 'Registered'}/></div><div className="workflow-metric"><b>{rows.length}</b><small>RECENT EXECUTIONS</small></div><div className="workflow-metric"><b>{successes + errors ? (100 * successes / (successes + errors)).toFixed(1) + '%' : '-'}</b><small>SUCCESS RATE</small></div><button className="row-more" aria-label={'Filter ' + w.name} onClick={() => { setFilter('all'); setQuery(w.name); document.getElementById('executions')?.scrollIntoView({ behavior: 'smooth' }); }}>...</button></article>;
            })}</div>
          </section>
          <section className="panel audit-panel" id="audit">
            <div className="panel-heading"><div><h2>Replay audit log</h2><p>Recorded approvals and recovery decisions.</p></div><span className="audit-count">{audit.length} records</span></div>
            <div className="table-wrap"><table><thead><tr><th>EVENT</th><th>ACTOR</th><th>ACTION</th><th>RECORDED AT</th></tr></thead><tbody>{audit.map(record => <tr key={record.id}><td><code>{record.event_id}</code></td><td>{record.actor}</td><td>{record.action === 'replay_approved_after_simulated_recovery' ? 'Replay approved with simulated recovery' : 'Replay approved'}</td><td>{formatTime(record.created_at)}</td></tr>)}</tbody></table>{audit.length === 0 && <div className="empty">Replay approvals will appear here.</div>}</div>
          </section>
          <footer>FlowGuard / Workflow reliability with control.</footer>
        </div>
      </main>
      {event && <div className="modal-backdrop" onMouseDown={e => e.target === e.currentTarget && setSelected(null)}><section className="event-modal" role="dialog" aria-modal="true" aria-labelledby="event-title"><button className="modal-close" onClick={() => setSelected(null)} aria-label="Close">&times;</button><div className="eyebrow">EXECUTION DETAILS</div><h2 id="event-title">{event.workflow}</h2><p className="modal-sub">{event.source} / <code>{event.id}</code></p><div className="modal-status"><span>Status</span><Pill status={statuses[event.status] || event.status}/></div><div className="timeline"><div className="timeline-item success-step"><i/>Event recorded<small>{formatTime(event.created_at)}</small></div>{selected.attempts.map(attempt => <div className="timeline-item" key={attempt.attempt_no}><i/>Attempt {attempt.attempt_no} / {statuses[attempt.outcome] || attempt.outcome}<small>{attempt.detail} / {formatTime(attempt.finished_at)}</small></div>)}</div>
        {isFailed(event) && <div className="diagnosis"><b>Failure analysis</b><p>{event.error || 'No error detail recorded.'} Review the attempt history before approving a replay.</p><small>Rule-based simulator insight</small></div>}
        {event.replay_approved_by && <p className="modal-sub">Replay approved by {event.replay_approved_by}.</p>}
        {isFailed(event) && !event.replay_approved_by && <><label className="recovery-option"><input type="checkbox" checked={simulateRecovery} onChange={e => setSimulateRecovery(e.target.checked)}/> Simulate destination restored before replay</label><button className="button-primary replay-button" disabled={busy} onClick={() => replay(event)}><Icon name="replay" size={16}/> Approve & replay</button></>}
      </section></div>}
      {registration && <div className="modal-backdrop"><section className="event-modal" role="dialog" aria-modal="true" aria-label="Register workflow"><button className="modal-close" aria-label="Close" onClick={() => setRegistration(null)}>&times;</button><h2>{registration.id ? 'Workflow registered' : 'New workflow'}</h2>{registration.id ? <div className="registration-details"><p>Webhook endpoint</p><code>/api/webhooks/{registration.id}/events</code><p>Signing secret (copy now)</p><code>{registration.signing_secret}</code><button className="button-primary test-webhook" disabled={busy} onClick={sendSignedTest}>Send signed test and duplicate</button><small>Uses synthetic data and the local simulator.</small></div> : <form className="registration-form" onSubmit={register}><label>Workflow name<input name="name" minLength={2} maxLength={100} required/></label><label>Trigger<input name="trigger" minLength={2} maxLength={120} required/></label><button className="button-primary" disabled={busy}>Register workflow</button></form>}</section></div>}
      {toast && <div className="toast-message" role="status">{toast} <button aria-label="Dismiss notification" onClick={() => setToast('')}>&times;</button></div>}
    </div>
  );
}
