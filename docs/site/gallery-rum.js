// Loaded by gallery.js only after opt-in on an official film page.
// MIT-licensed @cloudcare/browser-rum-slim 3.3.28, without session replay.
import './vendor/dataflux-rum-slim-3.3.28.js'

const events = new Set([
  'gallery_view', 'prompt_copy_click', 'prompt_copy_success',
  'prompt_copy_fallback', 'bilibili_open'
])

export function createReporter(group) {
  const rum = window.DATAFLUX_RUM
  const path = location.pathname.replace(/index\.html$/, '')
  const film = /^\/code-to-video\/films\/([a-z0-9-]+)\/$/.exec(path)?.[1]
  if (!rum || !film || location.origin !== 'https://ait-community.github.io' ||
      !['qa', 'reader'].includes(group)) return () => {}
  const context = { film_id: film, gallery_group: group }
  rum.init({
    applicationId: 'code_to_video',
    site: 'https://cn3-rum-openway.guance.com',
    // Public, ingestion-only Web client token. Never put a workspace token here.
    clientToken: 'f2537330e7b747fa9976ecef8f2f4f8b',
    service: 'code-to-video',
    env: group === 'qa' ? 'qa' : 'prod',
    version: '1.0.0',
    sessionSampleRate: 100,
    sessionOnErrorSampleRate: 0,
    sessionPersistence: 'local-storage',
    telemetrySampleRate: 0,
    tracingSampleRate: 0,
    trackUserInteractions: false,
    trackViewsManually: true,
    remoteConfiguration: false,
    visitorId: { enabled: false },
    beforeSend(event) {
      if (event.type !== 'view' &&
          !(event.type === 'action' && events.has(event.action?.target?.name))) return false
      // Discard incoming URL parameters, referrers and unrelated custom fields.
      event.view.url = location.origin + path
      event.view.referrer = ''
      event.context = { ...context }
      return true
    }
  })
  rum.startView({ name: film, url: location.origin + path })
  return (action, filmId) => {
    if (filmId === film && events.has(action)) rum.addAction(action, { ...context })
  }
}
