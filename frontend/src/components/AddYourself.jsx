// Add yourself to the current scenario as a driver or a rider, then run min-cost flow
// and see who you ride with. Your entry is only sent with this request; nothing is saved.
import { useState } from 'react'
import * as api from '../api.js'
import MapView from './MapView.jsx'

const REASON = {
  no_compatible_driver: 'No driver can reach you within their detour and arrival limits.',
  seats_taken: 'Some drivers could take you, but their seats went to riders the matching served instead.',
  no_feasible_route: 'A driver could take you, but adding you made their whole trip break a detour or arrival limit, and no other car had room.',
}

export default function AddYourself({ scenario, requestBody, closedCoords }) {
  const [role, setRole] = useState('rider')
  const [point, setPoint] = useState(null)
  const [seats, setSeats] = useState(2)
  const [depart, setDepart] = useState('07:45')
  const [arrive, setArrive] = useState('09:00')
  const [result, setResult] = useState(null)
  const [withYou, setWithYou] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const youId = role === 'driver' ? 'D_YOU' : 'R_YOU'

  async function findMatch() {
    setBusy(true)
    setError('')
    try {
      const sc = structuredClone(scenario)
      sc.name = `${scenario.name} + you`
      if (role === 'driver') {
        sc.drivers.push({ id: youId, name: 'You', home: point, seats, departAfter: depart, arriveBy: arrive, maxDetourMin: 10 })
      } else {
        sc.riders.push({ id: youId, name: 'You', pickup: point, arriveBy: arrive })
      }
      const res = await api.runMatch(requestBody(sc, 'flow'))
      setWithYou(sc)
      setResult(res)
    } catch (e) {
      setError(api.errorText(e))
    } finally {
      setBusy(false)
    }
  }

  let summary = null
  let focusDriver = null
  if (result) {
    if (role === 'rider') {
      const driver = Object.entries(result.assignments).find(([, rs]) => rs.includes(youId))?.[0]
      focusDriver = driver || null
      if (driver) {
        const route = result.routes.find((r) => r.driverId === driver)
        const d = withYou.drivers.find((x) => x.id === driver)
        const cost = result.costSharing.find((c) => c.personId === youId)
        summary = (
          <>
            <p><b>You ride with {driver}</b> ({d.name}).</p>
            <p>Pickup {route.riderOrder.indexOf(youId) + 1} of {route.riderOrder.length}. Leaves {route.departAt}, reaches campus at {route.arriveAt}.</p>
            {cost && <p>Your share of gas: ${cost.paysUsd.toFixed(2)} (driving alone: ${cost.soloCostUsd.toFixed(2)}).</p>}
          </>
        )
      } else {
        const why = result.unmatched.find((u) => u.riderId === youId)?.reason
        summary = <p><b>No ride this time.</b> {REASON[why]}</p>
      }
    } else {
      focusDriver = youId
      const riders = result.assignments[youId] || []
      const route = result.routes.find((r) => r.driverId === youId)
      const cost = result.costSharing.find((c) => c.personId === youId)
      summary = riders.length ? (
        <>
          <p><b>You pick up {riders.join(', ')}</b>, in that order.</p>
          {route && <p>Extra driving: {route.detourMin.toFixed(1)} min. You reach campus at {route.arriveAt}.</p>}
          {cost && <p>Your share of gas: ${cost.paysUsd.toFixed(2)} instead of ${cost.soloCostUsd.toFixed(2)} alone.</p>}
        </>
      ) : (
        <p><b>No riders for you.</b> Nobody compatible needed your seats once everyone else was matched.</p>
      )
    }
  }

  return (
    <div className="add">
      <div className="form">
        <h2>Add yourself</h2>
        <p className="note">Join the {scenario?.name} scenario, then see who min-cost flow matches you with. The current detour, rush hour and closure settings apply.</p>

        <label htmlFor="role">I am a</label>
        <select id="role" value={role} onChange={(e) => { setRole(e.target.value); setResult(null) }}>
          <option value="rider">Rider (I need a ride)</option>
          <option value="driver">Driver (I have seats)</option>
        </select>

        <label>{role === 'driver' ? 'Home' : 'Pickup point'}</label>
        <div className="note">{point ? `${point[0].toFixed(4)}, ${point[1].toFixed(4)}. Click the map to move it.` : 'Click the map to set it.'}</div>

        {role === 'driver' && (
          <>
            <label htmlFor="seats">Seats</label>
            <input id="seats" type="number" min="1" max="4" value={seats} onChange={(e) => setSeats(Math.max(1, Math.min(4, +e.target.value)))} />
            <label htmlFor="depart">Leave after</label>
            <input id="depart" type="time" value={depart} onChange={(e) => setDepart(e.target.value)} />
          </>
        )}
        <label htmlFor="arrive">Arrive on campus by</label>
        <input id="arrive" type="time" value={arrive} onChange={(e) => setArrive(e.target.value)} />

        <button className="btn-dark" disabled={!point || !scenario || busy} onClick={findMatch}>
          {busy ? 'Matching…' : 'Find my match'}
        </button>
        {error && <p className="note" style={{ color: '#c8202f' }} role="alert">{error}</p>}
        {summary && <div className="result-card" aria-live="polite">{summary}</div>}
      </div>

      <div className="mapwrap">
        <MapView
          scenario={withYou && result ? withYou : scenario}
          result={result}
          closedCoords={closedCoords}
          onPick={(lat, lon) => { setPoint([lat, lon]); setResult(null); setWithYou(null) }}
          youId={youId}
          youPoint={point}
          focusDriver={focusDriver}
        />
      </div>
    </div>
  )
}
