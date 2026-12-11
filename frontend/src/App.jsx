// RideLink front end: one control panel + four tabs.
// It never computes anything itself: it sends the scenario + settings to the API
// (see api.js) and draws the JSON that comes back.
import { useCallback, useEffect, useMemo, useState } from 'react'
import * as api from './api.js'
import ControlPanel from './components/ControlPanel.jsx'
import MapView from './components/MapView.jsx'
import GraphView from './components/GraphView.jsx'
import CompareView from './components/CompareView.jsx'
import AddYourself from './components/AddYourself.jsx'
import MetricsStrip, { ALG_NAME } from './components/MetricsStrip.jsx'

const TABS = [
  ['map', 'Map'],
  ['graph', 'Compatibility graph'],
  ['compare', 'Compare'],
  ['add', 'Add yourself'],
]

export default function App() {
  const [tab, setTab] = useState('map')
  const [scenarioNames, setScenarioNames] = useState([])
  const [presets, setPresets] = useState([])

  // Settings (the control panel)
  const [scenarioName, setScenarioName] = useState('tiny')
  const [scenario, setScenario] = useState(null) // the full scenario object being shown
  const [algorithm, setAlgorithm] = useState('flow')
  const [detour, setDetour] = useState(10)
  const [rushHour, setRushHour] = useState(false)
  const [closed, setClosed] = useState([]) // [{key, name, edges:[[u,v]...], coords:[[[lat,lon],[lat,lon]]...]}]
  const [picking, setPicking] = useState(false) // click-a-road-to-close mode

  // Results
  const [result, setResult] = useState(null)
  const [comparison, setComparison] = useState(null)
  const [graph, setGraph] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    api.listScenarios().then(setScenarioNames).catch((e) => setError(api.errorText(e)))
    api.listClosures().then(setPresets).catch(() => {})
  }, [])

  // Load a saved scenario when the picker changes.
  useEffect(() => {
    if (scenarioName === '__generated__') return
    api.getScenario(scenarioName).then(setScenario).catch((e) => setError(api.errorText(e)))
  }, [scenarioName])

  const closedEdges = useMemo(() => closed.flatMap((c) => c.edges), [closed])

  const requestBody = useCallback(
    (sc, alg) => ({
      scenario: sc,
      algorithm: alg,
      maxDetourOverride: detour,
      rushHour,
      closedRoads: closedEdges,
    }),
    [detour, rushHour, closedEdges],
  )

  const run = useCallback(async () => {
    if (!scenario) return
    setBusy(true)
    setError('')
    try {
      const body = requestBody(scenario, algorithm)
      const res = await api.runMatch(body)
      setResult(res)
      // The other two tabs are refreshed in the background.
      const [cmp, g] = await Promise.all([api.runCompare(body), api.graphStats(body)])
      setComparison(cmp)
      setGraph(g)
    } catch (e) {
      setError(api.errorText(e))
    } finally {
      setBusy(false)
    }
  }, [scenario, algorithm, requestBody])

  // Run once as soon as the first scenario has loaded, so the demo opens on a result.
  const [autoRan, setAutoRan] = useState(false)
  useEffect(() => {
    if (scenario && !autoRan) {
      setAutoRan(true)
      run()
    }
  }, [scenario, autoRan, run])

  async function onGenerate(params) {
    setError('')
    try {
      const sc = await api.generateScenario(params)
      setScenario(sc)
      setScenarioName('__generated__')
      setResult(null)
    } catch (e) {
      setError(api.errorText(e))
    }
  }

  async function onMapPick(lat, lon) {
    try {
      const e = await api.nearestEdge(lat, lon)
      const edges = e.hasReverse ? [[e.u, e.v], [e.v, e.u]] : [[e.u, e.v]]
      const key = `edge-${e.u}-${e.v}`
      if (closed.some((c) => c.key === key)) return
      setClosed((prev) => [...prev, { key, name: e.name || 'Unnamed road', edges, coords: [e.coords] }])
    } catch (err) {
      setError(api.errorText(err))
    }
  }

  function onPreset(id) {
    const p = presets.find((x) => x.id === id)
    if (!p) return
    const key = `preset-${id}`
    setClosed((prev) => (prev.some((c) => c.key === key) ? prev : [...prev, { key, name: p.name, edges: p.edges, coords: p.coords }]))
  }

  return (
    <div className="app">
      <ControlPanel
        scenarioNames={scenarioNames}
        scenarioName={scenarioName}
        setScenarioName={(n) => { setScenarioName(n); setResult(null) }}
        onGenerate={onGenerate}
        algorithm={algorithm}
        setAlgorithm={setAlgorithm}
        detour={detour}
        setDetour={setDetour}
        rushHour={rushHour}
        setRushHour={setRushHour}
        presets={presets}
        onPreset={onPreset}
        closed={closed}
        removeClosed={(key) => setClosed((prev) => prev.filter((c) => c.key !== key))}
        clearClosed={() => setClosed([])}
        picking={picking}
        setPicking={(v) => { setPicking(v); if (v) setTab('map') }}
        onRun={run}
        busy={busy}
        error={error}
      />

      <main className="main">
        <nav className="tabs" role="tablist">
          {TABS.map(([id, label]) => (
            <button key={id} role="tab" aria-selected={tab === id} onClick={() => setTab(id)}>
              {label}
            </button>
          ))}
          {result && scenario && result.scenario === scenario.name && (
            <span className="context">
              {ALG_NAME[result.algorithm]} on {scenario.name}: {scenario.drivers.length} drivers, {scenario.riders.length} riders
            </span>
          )}
        </nav>

        <MetricsStrip result={result} scenario={scenario} busy={busy} />

        <section className="view">
          {tab === 'map' && (
            <MapView
              scenario={scenario}
              result={result}
              closedCoords={closed.flatMap((c) => c.coords)}
              picking={picking}
              onPick={picking ? onMapPick : undefined}
            />
          )}
          {tab === 'graph' && <GraphView graph={graph} result={result} />}
          {tab === 'compare' && <CompareView comparison={comparison} />}
          {tab === 'add' && (
            <AddYourself
              scenario={scenario}
              requestBody={requestBody}
              closedCoords={closed.flatMap((c) => c.coords)}
            />
          )}
        </section>
      </main>
    </div>
  )
}
