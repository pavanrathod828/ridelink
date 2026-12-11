// The compatibility graph B: drivers in the left column, riders in the right column.
// Thin grey line = compatible pair. Thick dark line = matched by the last run.
// Gold ring = rider in the constricted set. Red rider = no compatible driver at all.
import { useEffect, useMemo, useRef, useState } from 'react'
import ForceGraph2D from 'react-force-graph-2d'

function useSize(ref) {
  const [size, setSize] = useState({ width: 600, height: 500 })
  useEffect(() => {
    if (!ref.current) return
    const ro = new ResizeObserver(([e]) => setSize({ width: e.contentRect.width, height: e.contentRect.height }))
    ro.observe(ref.current)
    return () => ro.disconnect()
  }, [ref])
  return size
}

export default function GraphView({ graph, result }) {
  const boxRef = useRef(null)
  const fgRef = useRef(null)
  const { width, height } = useSize(boxRef)

  const sameRun = result && graph && result.scenario === graph.scenario
  const matched = useMemo(() => {
    const s = new Set()
    if (sameRun) Object.entries(result.assignments).forEach(([d, rs]) => rs.forEach((r) => s.add(`${d}|${r}`)))
    return s
  }, [result, sameRun])
  const removed = useMemo(
    () => new Set(sameRun ? (result.removedEdges || []).map(([d, r]) => `${d}|${r}`) : []),
    [result, sameRun],
  )

  const data = useMemo(() => {
    if (!graph) return { nodes: [], links: [] }
    const constricted = new Set(graph.constricted.riders)
    const degree0 = new Set(graph.stats.degree0Riders)
    const drivers = graph.nodes.filter((n) => n.kind === 'driver')
    const riders = graph.nodes.filter((n) => n.kind === 'rider')
    // Both columns span the same height: 14 px per node of the longer column.
    const span = 14 * Math.max(drivers.length, riders.length, 2)
    const column = (list, x) =>
      list.map((n, i) => ({
        ...n,
        fx: x,
        fy: list.length === 1 ? 0 : -span / 2 + (i * span) / (list.length - 1),
        constricted: constricted.has(n.id),
        isolated: degree0.has(n.id),
      }))
    return {
      nodes: [...column(drivers, -220), ...column(riders, 220)],
      links: graph.edges.map((e) => ({
        ...e,
        matched: matched.has(`${e.source}|${e.target}`),
        removed: removed.has(`${e.source}|${e.target}`),
      })),
    }
  }, [graph, matched, removed])

  useEffect(() => {
    const t = setTimeout(() => fgRef.current?.zoomToFit(300, 30), 120)
    return () => clearTimeout(t)
  }, [data, width, height])

  if (!graph) return <div className="page note">Press Run match to build the compatibility graph.</div>
  const s = graph.stats
  const c = graph.constricted

  return (
    <div className="split">
      <div className="graph-box" ref={boxRef}>
        <ForceGraph2D
          ref={fgRef}
          width={width}
          height={height}
          graphData={data}
          cooldownTicks={0}
          enableNodeDrag={false}
          linkColor={(l) => (l.matched ? '#18231f' : l.removed ? '#c8202f' : 'rgba(90,103,98,0.18)')}
          linkWidth={(l) => (l.matched ? 3 : l.removed ? 2 : 0.6)}
          linkLineDash={(l) => (l.removed ? [4, 3] : null)}
          linkLabel={(l) => `${l.source.id ?? l.source} – ${l.target.id ?? l.target}: detour ${l.detourMin} min`}
          nodeLabel={(n) => `${n.id} ${n.name} (${n.kind === 'driver' ? `${n.seats} seats, ` : ''}degree ${n.degree})`}
          nodeCanvasObject={(n, ctx, scale) => {
            const r = 5
            ctx.beginPath()
            ctx.arc(n.x, n.y, r, 0, 2 * Math.PI)
            ctx.fillStyle = n.kind === 'driver' ? '#1f5fbf' : n.isolated ? '#c8202f' : '#e8871e'
            ctx.fill()
            if (n.constricted) {
              ctx.lineWidth = 2.5
              ctx.strokeStyle = '#f2c14e'
              ctx.stroke()
            }
            const fs = Math.max(10 / scale, 3)
            ctx.font = `600 ${fs}px Overpass, sans-serif`
            ctx.fillStyle = '#18231f'
            ctx.textBaseline = 'middle'
            ctx.textAlign = n.kind === 'driver' ? 'right' : 'left'
            ctx.fillText(n.id, n.x + (n.kind === 'driver' ? -8 : 8), n.y)
          }}
        />
      </div>

      <div className="side">
        <h2>Graph B</h2>
        <p className="note">Each line is a driver and rider who could share a ride within the detour and arrival limits.</p>
        <table className="kv">
          <tbody>
            <tr><td>Drivers / riders</td><td>{s.drivers} / {s.riders}</td></tr>
            <tr><td>Seats offered</td><td>{s.seats}</td></tr>
            <tr><td>Compatible pairs</td><td>{s.pairs}</td></tr>
            <tr><td>Density</td><td>{(s.density * 100).toFixed(1)}%</td></tr>
            <tr><td>Average rider degree</td><td>{s.avgRiderDegree}</td></tr>
            <tr><td>Riders nobody can serve</td><td>{s.degree0Riders.length}</td></tr>
            <tr><td>Connected components</td><td>{s.components}</td></tr>
          </tbody>
        </table>

        <h3>Constricted set</h3>
        {c.found ? (
          <>
            <p className="note">
              These {c.size} riders are compatible only with drivers who have {c.seats} seats in total,
              so at least {c.size - c.seats} of them cannot ride, whatever algorithm we use.
            </p>
            <table className="kv">
              <tbody>
                <tr><td>Riders in S</td><td>{c.riders.join(', ')}</td></tr>
                <tr><td>Their drivers N(S)</td><td>{c.drivers.join(', ')}</td></tr>
                <tr><td>|S| vs seats(N(S))</td><td>{c.size} &gt; {c.seats}</td></tr>
              </tbody>
            </table>
          </>
        ) : (
          <p className="note">None: every rider with a compatible driver could be served at the same time.</p>
        )}
        {s.degree0Riders.length > 0 && (
          <p className="note">No compatible driver: {s.degree0Riders.join(', ')}</p>
        )}

        <h3>Key</h3>
        <p className="note">Blue = driver, orange = rider, red = rider with no compatible driver, gold ring = in the constricted set. Thick line = matched by the last run. Dashed red = pair removed by route repair (fine alone, but the whole trip broke a limit). Hover a line to see its detour.</p>
      </div>
    </div>
  )
}
