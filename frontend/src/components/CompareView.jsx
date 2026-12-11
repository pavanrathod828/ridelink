// Greedy vs min-cost flow vs stable on exactly the same input.
// One small bar chart per metric (their scales differ too much for one shared axis),
// then the full metrics table.
import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

const ALGS = [
  ['greedy', 'Greedy', '#8c5a00'],
  ['flow', 'Flow', '#0e5c3a'],
  ['stable', 'Stable', '#1f5fbf'],
]
const CHARTS = [
  ['ridersMatched', 'Riders matched', 'more is better'],
  ['totalDetourMin', 'Total detour (min)', 'less is better'],
  ['avgDetourMin', 'Detour per rider (min)', 'less is better'],
  ['blockingPairs', 'Blocking pairs', '0 means stable'],
]
const ROWS = [
  ['ridersMatched', 'Riders matched', 'max'],
  ['matchedPct', 'Riders matched (%)', 'max'],
  ['seatsFilledPct', 'Seats filled (%)', 'max'],
  ['driversUsed', 'Drivers carrying riders', null],
  ['totalDetourMin', 'Total detour (min)', 'min'],
  ['avgDetourMin', 'Average detour per rider (min)', 'min'],
  ['carTripsRemoved', 'Car trips removed', 'max'],
  ['milesSaved', 'Miles saved', 'max'],
  ['blockingPairs', 'Blocking pairs', 'min'],
  ['matchedBeforeRepair', 'Matched before route repair', null],
  ['repairIterations', 'Route repair rounds', 'min'],
  ['edgesRemovedByRepair', 'Pairs removed by route repair', 'min'],
  ['ridersSavingMoney', 'Riders paying less than driving alone', null],
  ['runtimeMs', 'Runtime (ms)', null],
]

export default function CompareView({ comparison }) {
  if (!comparison) return <div className="page note">Press Run match to compare the three algorithms.</div>
  const m = Object.fromEntries(ALGS.map(([id]) => [id, comparison[id].metrics]))

  return (
    <div className="page">
      <h2>Same drivers, same riders, three algorithms</h2>
      <p className="note">
        Compatible pairs: {m.flow.bPairs}. Riders with no compatible driver: {m.flow.degree0Riders}.
        Each matching is repaired until every car's whole trip is feasible; blocking pairs are counted on that final matching.
      </p>

      <div className="charts">
        {CHARTS.map(([key, title, hint]) => (
          <div className="chart" key={key}>
            <h3>{title}</h3>
            <div className="note" style={{ fontSize: '0.8rem' }}>{hint}</div>
            <ResponsiveContainer width="100%" height={190}>
              <BarChart data={ALGS.map(([id, label, color]) => ({ label, color, value: m[id][key] }))}
                margin={{ top: 22, right: 4, bottom: 0, left: -18 }}>
                <XAxis dataKey="label" tick={{ fontSize: 14 }} />
                <YAxis tick={{ fontSize: 12 }} allowDecimals={key === 'avgDetourMin'} />
                <Tooltip cursor={{ fill: 'rgba(0,0,0,0.04)' }} />
                <Bar dataKey="value" isAnimationActive={false} minPointSize={3}>
                  {ALGS.map(([id, , color]) => <Cell key={id} fill={color} />)}
                  <LabelList dataKey="value" position="top" style={{ fontWeight: 700, fontSize: 14 }} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        ))}
      </div>

      <table className="metrics">
        <thead>
          <tr><th>Metric</th>{ALGS.map(([id, label]) => <th key={id}>{label}</th>)}</tr>
        </thead>
        <tbody>
          {ROWS.map(([key, label, better]) => {
            const vals = ALGS.map(([id]) => m[id][key])
            const best = better === 'max' ? Math.max(...vals) : better === 'min' ? Math.min(...vals) : null
            return (
              <tr key={key}>
                <td>{label}</td>
                {vals.map((v, i) => <td key={i} className={best !== null && v === best ? 'best' : ''}>{v}</td>)}
              </tr>
            )
          })}
        </tbody>
      </table>
      <p className="note">Bold marks the best value in each row where one direction is better.</p>
    </div>
  )
}
