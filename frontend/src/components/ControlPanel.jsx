// The green "freeway sign" on the left: every setting that goes into a match request.
import { useState } from 'react'

const ALGORITHMS = [
  ['greedy', 'Greedy'],
  ['flow', 'Flow'],
  ['stable', 'Stable'],
]

export default function ControlPanel(p) {
  const [gen, setGen] = useState({ nDrivers: 20, nRiders: 40, seed: 1, layout: 'spread' })
  const generating = p.scenarioName === '__generated__'

  return (
    <aside className="panel">
      <div className="sign">
        <h1>RideLink</h1>
        <span className="exit">To CSULB</span>
        <p className="lede">Matches commuting drivers with riders so the most students get a ride with the least extra driving.</p>

        <div className="field">
          <label htmlFor="scenario">Scenario</label>
          <select
            id="scenario"
            value={p.scenarioName}
            onChange={(e) => p.setScenarioName(e.target.value)}
          >
            {p.scenarioNames.map((n) => (
              <option key={n} value={n}>{n}</option>
            ))}
            <option value="__generated__">Generate a new one…</option>
          </select>
        </div>

        {generating && (
          <div className="field">
            <div className="row3">
              <div>
                <label className="small" htmlFor="g-d">Drivers</label>
                <input id="g-d" type="number" min="1" max="200" value={gen.nDrivers}
                  onChange={(e) => setGen({ ...gen, nDrivers: +e.target.value })} />
              </div>
              <div>
                <label className="small" htmlFor="g-r">Riders</label>
                <input id="g-r" type="number" min="1" max="400" value={gen.nRiders}
                  onChange={(e) => setGen({ ...gen, nRiders: +e.target.value })} />
              </div>
              <div>
                <label className="small" htmlFor="g-s">Seed</label>
                <input id="g-s" type="number" value={gen.seed}
                  onChange={(e) => setGen({ ...gen, seed: +e.target.value })} />
              </div>
            </div>
            <div className="row" style={{ marginTop: 8 }}>
              <select aria-label="Layout" value={gen.layout} onChange={(e) => setGen({ ...gen, layout: e.target.value })}>
                <option value="spread">Spread out</option>
                <option value="clustered">Clustered</option>
              </select>
              <button className="btn-ghost" onClick={() => p.onGenerate(gen)}>Generate</button>
            </div>
          </div>
        )}

        <div className="field">
          <span className="label" id="alg-label">Algorithm</span>
          <div className="seg" role="group" aria-labelledby="alg-label">
            {ALGORITHMS.map(([id, label]) => (
              <button key={id} aria-pressed={p.algorithm === id} onClick={() => p.setAlgorithm(id)} title={id === "flow" ? "Min-cost max-flow" : undefined}>
                {label}
              </button>
            ))}
          </div>
        </div>

        <div className="field">
          <label htmlFor="detour">
            Max detour <span className="range-value">{p.detour} min</span>
          </label>
          <input id="detour" type="range" min="0" max="20" step="1" value={p.detour}
            onChange={(e) => p.setDetour(+e.target.value)} />
        </div>

        <div className="field">
          <label className="toggle">
            <input type="checkbox" checked={p.rushHour} onChange={(e) => p.setRushHour(e.target.checked)} />
            Rush hour (every road 1.5× slower)
          </label>
        </div>

        <div className="field">
          <label htmlFor="preset">Close a road</label>
          <select id="preset" value="" onChange={(e) => p.onPreset(e.target.value)}>
            <option value="">Add a preset closure…</option>
            {p.presets.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </select>
          <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
            <button className="btn-ghost" aria-pressed={p.picking} onClick={() => p.setPicking(!p.picking)}>
              {p.picking ? 'Done picking' : 'Click roads on the map'}
            </button>
            {p.closed.length > 0 && (
              <button className="btn-ghost" onClick={p.clearClosed}>Clear all</button>
            )}
          </div>
          {p.closed.length > 0 && (
            <ul className="closed-list">
              {p.closed.map((c) => (
                <li key={c.key}>
                  {c.name}{' '}
                  <button className="btn-ghost" style={{ padding: '0 6px', fontSize: '0.75rem' }}
                    onClick={() => p.removeClosed(c.key)} aria-label={`Reopen ${c.name}`}>reopen</button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <button className="run" onClick={p.onRun} disabled={p.busy}>
          {p.busy ? 'Matching…' : 'Run match'}
        </button>
        {p.error && <div className="error" role="alert">{p.error}</div>}
      </div>
    </aside>
  )
}
