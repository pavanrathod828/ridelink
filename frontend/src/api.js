// All calls to the FastAPI back end. The front end never computes paths or matchings:
// it sends a scenario + settings and draws what comes back.
import axios from 'axios'

const http = axios.create({ baseURL: '/' })

export const listScenarios = () => http.get('scenarios').then((r) => r.data)
export const getScenario = (name) => http.get(`scenarios/${name}`).then((r) => r.data)
export const generateScenario = (params) => http.post('scenarios', params).then((r) => r.data)
export const runMatch = (body) => http.post('match', body).then((r) => r.data)
export const runCompare = (body) => http.post('compare', body).then((r) => r.data)
export const graphStats = (body) => http.post('graph/stats', body).then((r) => r.data)
export const listClosures = () => http.get('closures').then((r) => r.data)
export const nearestEdge = (lat, lon) => http.get('edge/nearest', { params: { lat, lon } }).then((r) => r.data)

// Turn an axios error into one readable line for the UI.
export function errorText(err) {
  const d = err?.response?.data?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d)) return d.map((x) => `${x.loc?.slice(1).join('.')}: ${x.msg}`).join('; ')
  return err?.message || 'Request failed'
}
