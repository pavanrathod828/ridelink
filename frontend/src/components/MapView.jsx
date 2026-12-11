// The map: drivers (blue), riders (orange, red if unmatched), campus (gold star),
// one colored route per driver, closed roads as dashed red lines.
import { useEffect, useMemo } from 'react'
import L from 'leaflet'
import { CircleMarker, MapContainer, Marker, Polyline, TileLayer, Tooltip, useMap, useMapEvents } from 'react-leaflet'

export const ROUTE_COLORS = [
  '#1f5fbf', '#7b3fa0', '#0f8b8d', '#b8336a', '#3d7a1e', '#8c5a00',
  '#2e4057', '#d1495b', '#00798c', '#6a4c93', '#a23e48', '#4f6d7a',
]
const REASON = {
  no_compatible_driver: 'No compatible driver (detour or time limits)',
  seats_taken: 'Compatible drivers, but their seats went to others',
  no_feasible_route: 'No feasible route: every car that could take this rider broke a detour or arrival limit',
}
const campusIcon = L.divIcon({ className: 'campus-icon', html: '★', iconSize: [30, 30], iconAnchor: [15, 15] })
const youIcon = L.divIcon({ className: 'you-icon', html: 'You', iconSize: [36, 24], iconAnchor: [18, 12] })

function ClickHandler({ onClick }) {
  useMapEvents({ click: (e) => onClick?.(e.latlng.lat, e.latlng.lng) })
  return null
}

// Zoom to everyone in the scenario whenever the scenario changes.
function FitToScenario({ scenario }) {
  const map = useMap()
  const fit = () => {
    if (!scenario) return
    const pts = [scenario.destination, ...scenario.drivers.map((d) => d.home), ...scenario.riders.map((r) => r.pickup)]
    map.fitBounds(L.latLngBounds(pts), { padding: [40, 40], maxZoom: 15 })
  }
  // Leaflet measures its box once; re-measure whenever the layout resizes it.
  useEffect(() => {
    const ro = new ResizeObserver(() => map.invalidateSize())
    ro.observe(map.getContainer())
    return () => ro.disconnect()
  }, [map])
  useEffect(() => {
    map.invalidateSize()
    fit()
  }, [scenario?.name, scenario?.drivers?.length, scenario?.riders?.length]) // eslint-disable-line react-hooks/exhaustive-deps
  return null
}

export default function MapView({ scenario, result, closedCoords = [], picking, onPick, youId, youPoint, focusDriver }) {
  const colorOf = useMemo(() => {
    const m = {}
    scenario?.drivers.forEach((d, i) => { m[d.id] = ROUTE_COLORS[i % ROUTE_COLORS.length] })
    return m
  }, [scenario])

  const driverOf = useMemo(() => {
    const m = {}
    Object.entries(result?.assignments || {}).forEach(([d, rs]) => rs.forEach((r) => { m[r] = d }))
    return m
  }, [result])
  const unmatched = useMemo(() => Object.fromEntries((result?.unmatched || []).map((u) => [u.riderId, u.reason])), [result])
  const sameScenario = result && scenario && result.scenario === scenario.name

  // When a driver is in focus (Add yourself), everything else is drawn faintly.
  const faint = (driverId) => focusDriver && driverId !== focusDriver

  return (
    <div className={`map ${picking ? 'picking' : ''}`}>
      <MapContainer center={[33.7838, -118.1141]} zoom={13} style={{ height: '100%', width: '100%' }}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <FitToScenario scenario={scenario} />
        <ClickHandler onClick={onPick} />

        {sameScenario && result.routes.filter((r) => r.riderOrder.length > 0 || focusDriver === r.driverId).map((r) => (
          <Polyline key={r.driverId} positions={r.polyline}
            pathOptions={{ color: colorOf[r.driverId], weight: faint(r.driverId) ? 3 : 5, opacity: faint(r.driverId) ? 0.2 : 0.85 }}>
            <Tooltip sticky>
              {r.driverId}: {r.riderOrder.length} rider(s), {r.travelTimeMin.toFixed(1)} min, detour {r.detourMin.toFixed(1)} min
            </Tooltip>
          </Polyline>
        ))}

        {closedCoords.map((c, i) => (
          <Polyline key={`c${i}`} positions={c} pathOptions={{ color: '#c8202f', weight: 6, dashArray: '8 8' }} />
        ))}

        {scenario?.drivers.map((d) => (
          <CircleMarker key={d.id} center={d.home} radius={d.id === youId ? 11 : 8}
            pathOptions={{ color: '#fff', weight: 2, fillColor: '#1f5fbf', fillOpacity: faint(d.id) ? 0.3 : 1 }}>
            <Tooltip>
              <b>{d.id}</b> {d.name}<br />
              {d.seats} seat(s), leaves {d.departAfter}, arrive by {d.arriveBy}
              {sameScenario && <><br />Carrying: {(result.assignments[d.id] || []).join(', ') || 'nobody'}</>}
            </Tooltip>
          </CircleMarker>
        ))}

        {scenario?.riders.map((r) => {
          const isUnmatched = sameScenario && unmatched[r.id]
          const d = driverOf[r.id]
          return (
            <CircleMarker key={r.id} center={r.pickup} radius={r.id === youId ? 11 : 7}
              pathOptions={{
                color: '#fff', weight: 2,
                fillColor: isUnmatched ? '#c8202f' : '#e8871e',
                fillOpacity: focusDriver && d !== focusDriver && r.id !== youId ? 0.3 : 1,
              }}>
              <Tooltip>
                <b>{r.id}</b> {r.name}<br />arrive by {r.arriveBy}
                {sameScenario && (isUnmatched ? <><br /><b>Unmatched:</b> {REASON[unmatched[r.id]]}</> : <><br />Rides with {d}</>)}
              </Tooltip>
            </CircleMarker>
          )
        })}

        {scenario && <Marker position={scenario.destination} icon={campusIcon}><Tooltip>CSULB campus</Tooltip></Marker>}
        {youPoint && <Marker position={youPoint} icon={youIcon} />}
      </MapContainer>

      {picking && <div className="hint">Click a road to close it</div>}

      <div className="legend" aria-label="Map legend">
        <div><span className="dot" style={{ background: '#1f5fbf' }} /> Driver</div>
        <div><span className="dot" style={{ background: '#e8871e' }} /> Rider with a ride</div>
        <div><span className="dot" style={{ background: '#c8202f' }} /> Rider without a ride</div>
        <div><span className="star">★</span> Campus</div>
        <div><span className="dash" /> Closed road</div>
      </div>
    </div>
  )
}
