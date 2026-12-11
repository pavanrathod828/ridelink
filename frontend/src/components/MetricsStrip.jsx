// The numbers above every tab: how well did the last match do?
export const ALG_NAME = { greedy: 'Greedy', flow: 'Min-cost flow', stable: 'Stable (Gale–Shapley)' }

function Stat({ value, label }) {
  return (
    <div className="stat">
      <div className="v">{value}</div>
      <div className="k">{label}</div>
    </div>
  )
}

export default function MetricsStrip({ result, scenario, busy }) {
  if (!result || !scenario || result.scenario !== scenario.name) {
    return (
      <div className="strip">
        <span className="note">{busy ? 'Matching…' : 'Press Run match to see results for this scenario.'}</span>
      </div>
    )
  }
  const m = result.metrics
  return (
    <div className="strip" aria-live="polite">
      <Stat value={`${m.matchedPct}%`} label={`riders matched (${m.ridersMatched} of ${m.ridersTotal})`} />
      <Stat value={`${m.totalDetourMin} min`} label="total detour" />
      <Stat value={m.blockingPairs} label="blocking pairs" />
      <Stat value={m.edgesRemovedByRepair} label={`pairs removed by route repair (${m.repairIterations} rounds)`} />
      <Stat value={`${m.milesSaved} mi`} label="miles saved" />
    </div>
  )
}
