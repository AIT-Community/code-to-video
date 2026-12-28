'use strict'
document.documentElement.classList.add('js')
const $ = (s, root = document) => root.querySelector(s)
const all = (s, root = document) => Array.from(root.querySelectorAll(s))
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)')

function carousel() {
  const cinema = $('.cinema')
  const slides = all('.feature', cinema)
  const choices = all('[data-pick]', cinema)
  let current = 0
  function select(i) {
    current = (i + slides.length) % slides.length
    slides.forEach((el, j) => { el.hidden = j !== current })
    choices.forEach((el, j) => el.setAttribute('aria-pressed', j === current))
    $('.index', cinema).textContent = String(current + 1).padStart(2, '0')
    $('#announce').textContent = slides[current].getAttribute('aria-label')
  }
  choices.forEach((btn,i) => btn.addEventListener('click', () => select(i)))
  $('.prev', cinema).addEventListener('click', () => select(current - 1))
  $('.next', cinema).addEventListener('click', () => select(current + 1))
  cinema.addEventListener('keydown', event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key)) return
    event.preventDefault()
    const wasPick = event.target.matches('[data-pick]')
    select(current + (event.key === 'ArrowLeft' ? -1 : 1))
    if (wasPick || event.target.closest('.feature')) choices[current].focus()
  })
  let start
  cinema.addEventListener('touchstart', event => {
    start = event.touches.length === 1 ? event.touches[0] : null
  }, { passive:true })
  cinema.addEventListener('touchend', event => {
    if (!start) return
    const dx = event.changedTouches[0].clientX - start.clientX
    const dy = event.changedTouches[0].clientY - start.clientY
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 2) select(current + (dx > 0 ? -1 : 1))
    start = null
  }, { passive:true })

  const dialog = $('#theatre')
  const player = $('video', dialog)
  player.addEventListener('error', () => {
    if (player.hasAttribute('src')) $('.error', dialog).hidden = false
  })
  for (const link of all('.preview', cinema)) {
    link.addEventListener('click', e => {
      if (!dialog.showModal || e.ctrlKey || e.metaKey || e.shiftKey) return
      e.preventDefault()
      $('.error', dialog).hidden = true
      $('#now').textContent = link.dataset.name
      const start = Number(link.dataset.start)
      $('.clip-note', dialog).textContent = '正片第 ' + start + ' 至 ' + (start + 10) + ' 秒'
      $('.dialog-bottom a', dialog).href = link.dataset.link
      player.poster = $('.backdrop', link.closest('.feature')).src
      player.src = link.href
      dialog.showModal()
      player.play().catch(() => { /* 浏览器限制自动播放时保留原生播放键。 */ })
    })
  }
  function stop() {
    player.pause()
    player.removeAttribute('src')
    player.load()
  }
  dialog.addEventListener('close', stop)
  window.addEventListener('pagehide', () => { if (dialog.open) dialog.close() })
}

function collection() {
  const panel = $('.collection')
  const cards = all('.tile', panel)
  const tabs = all('[data-filter]')
  const views = all('[data-view]')
  let clear = () => {}
  const memory = 'ctv:collection'
  function filter(key) {
    clear()
    let count = 0
    cards.forEach(card => {
      card.hidden = key !== '全部' && card.dataset.kind !== key
      if (!card.hidden) count++
    })
    $('.count').textContent = count
    panel.dataset.all = key === '全部'
    tabs.forEach(btn => btn.setAttribute('aria-pressed', btn.dataset.filter === key))
    history.replaceState({ ...history.state, filter:key }, '')
  }
  function layout(value) {
    clear()
    views.forEach(btn => btn.setAttribute('aria-pressed', btn.dataset.view === value))
    panel.dataset.layout = value
    try { sessionStorage.setItem(memory, value) } catch {}
  }
  tabs.forEach(btn => btn.addEventListener('click', () => filter(btn.dataset.filter)))
  views.forEach(btn => btn.addEventListener('click', () => layout(btn.dataset.view)))
  if (tabs.some(btn => btn.dataset.filter === history.state?.filter)) filter(history.state.filter)
  try { if (sessionStorage.getItem(memory) === 'list') layout('list') } catch {}

  // 悬停稳定后才加载一份预览，离开时释放媒体。
  for (const card of cards) {
    const still = $('.still', card)
    card.addEventListener('pointerenter', e => {
      if (e.pointerType !== 'mouse' || reduced.matches || navigator.connection?.saveData) return
      clear()
      const gif = still.dataset.media.endsWith('.gif')
      const media = document.createElement(gif ? 'img' : 'video')
      media.className = 'sample'
      media.setAttribute('aria-hidden', 'true')
      if (gif) media.alt = ''
      else { media.muted = true; media.playsInline = true }
      media.addEventListener(gif ? 'load' : 'playing', () => media.classList.add('ready'))
      media.addEventListener('error', () => media.remove())
      const timer = setTimeout(() => {
        still.append(media)
        media.src = still.dataset.media
        if (!gif) media.play().catch(() => media.remove())
      }, 330)
      clear = () => {
        clearTimeout(timer)
        if (!gif) media.pause()
        media.remove()
        media.removeAttribute('src')
        if (!gif) media.load()
      }
    })
    card.addEventListener('pointerleave', () => clear())
  }
  window.addEventListener('pagehide', () => clear())
  document.addEventListener('visibilitychange', () => { if(document.hidden) clear() })
  const reveal = $('.tagline')
  if (window.IntersectionObserver && !reduced.matches) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(x => x.isIntersecting)) { reveal.classList.add('in-view'); observer.disconnect() }
    },{ threshold:0.3 })
    observer.observe(reveal)
  }
}

// Only the official gallery can opt in. A fork or a local preview stays offline.
function galleryStats() {
  const off = () => false
  if (location.origin !== 'https://ait-community.github.io') return off
  const path = location.pathname.replace(/index\.html$/, '')
  const film = /^\/code-to-video\/films\/([a-z0-9-]+)\/$/.exec(path)?.[1]
  if (path !== '/code-to-video/' && !(film && $('[data-copy]'))) return off
  if ($('link[rel="canonical"]')?.href !== location.origin + path) return off

  const links = $('footer .links')
  const settings = document.createElement('button')
  settings.dataset.statsSettings = ''
  links.append(settings)
  const blocked = () => navigator.globalPrivacyControl === true ||
    [navigator.doNotTrack, navigator.msDoNotTrack, window.doNotTrack].some(x => x === '1' || x === 'yes')
  function unavailable(message) {
    settings.replaceWith(document.createTextNode('访问统计已关闭（' + message + '）'))
    return off
  }
  if (blocked()) return unavailable('浏览器隐私设置')

  // Keep QA and its choice in this tab. Never change a reader's preference in QA.
  const key = 'code-to-video:stats:v1'
  const qaKey = 'code-to-video:qa'
  let group, storage, choice
  try {
    if (new URLSearchParams(location.search).get('gallery_qa') === '1') sessionStorage.setItem(qaKey, '1')
    group = sessionStorage.getItem(qaKey) === '1' ? 'qa' : 'reader'
    storage = group === 'qa' ? sessionStorage : localStorage
    choice = storage.getItem(key)
  } catch { return unavailable('无法保存偏好') }

  const notice = document.createElement('aside')
  notice.id = 'gallery-consent'
  notice.dataset.galleryConsent = ''
  notice.setAttribute('aria-label', '访问统计设置')
  notice.innerHTML = `
    <div class="wrap">
      <p><strong>作品访问统计</strong>允许后，观测云会接收作品页访问、复制提示词的点击和结果、B 站跳转，以及浏览器和网络信息。不会读取剪贴板。可随时在页脚撤回。</p>
      <div class="choices">
        <button class="btn outline" data-stats-allow>允许</button>
        <button class="btn outline" data-stats-deny>拒绝</button>
      </div>
    </div>`
  const allow = $('[data-stats-allow]', notice)
  const deny = $('[data-stats-deny]', notice)
  $('header.topbar').before(notice)
  settings.setAttribute('aria-controls', notice.id)
  function display(open) {
    notice.hidden = !open
    settings.setAttribute('aria-expanded', String(open))
    settings.textContent = choice === 'yes' ? '访问统计 · 已开启' : '访问统计设置'
    deny.textContent = choice === 'yes' ? '撤回同意' : '拒绝'
  }
  settings.addEventListener('click', () => {
    $('footer').before(notice)
    display(true)
    allow.focus()
  })

  let enabled = false, report
  const pending = []
  function track(action) {
    if (!enabled) return false
    try {
      if (blocked() || storage.getItem(key) !== 'yes') return false
      if (report) report(action, film)
      else if (pending.length < 32) pending.push(action)
      return true
    } catch { return false }
  }
  function activate() {
    if (enabled || !film || choice !== 'yes' || blocked()) return
    enabled = true
    track('gallery_view')
    import('./gallery-rum.js').then(({ createReporter }) => {
      if (!enabled || blocked() || storage.getItem(key) !== 'yes') return
      report = createReporter(group)
      pending.splice(0).forEach(track)
    }).catch(() => { enabled = false; pending.length = 0 })
  }
  function update(next) {
    const revoked = choice === 'yes' && next !== 'yes'
    choice = next
    display(choice !== 'yes' && choice !== 'no')
    if (choice === 'yes') activate()
    else if (revoked) {
      enabled = false
      pending.length = 0
      location.reload() // Unload the SDK as well, with the decision already saved.
    }
  }
  function save(value) {
    try {
      storage.setItem(key, value)
      if (storage.getItem(key) !== value) throw new Error()
    } catch {
      // Removing the old permission can still work when the storage quota is full.
      if (value === 'no' && choice === 'yes') {
        try { storage.removeItem(key) } catch {}
        update('no')
      }
      notice.remove()
      unavailable('无法保存偏好')
      enabled = false
      return
    }
    const inFooter = notice.nextElementSibling === $('footer')
    update(value)
    if (inFooter) settings.focus()
  }
  allow.addEventListener('click', () => save('yes'))
  deny.addEventListener('click', () => save('no'))
  function refresh() {
    try { update(blocked() ? 'no' : storage.getItem(key)) }
    catch { update('no') }
  }
  window.addEventListener('storage', e => {
    if (e.storageArea === storage && (!e.key || e.key === key)) refresh()
  })
  window.addEventListener('pageshow', e => { if (e.persisted) refresh() })
  update(choice)
  return track
}

function detail(track) {
  const btn = $('[data-copy]')
  const pre = $('#prompt pre')
  const fullFilm = $('.work .actions a[href^="https://www.bilibili.com/video/"]')
  fullFilm?.addEventListener('click', () => track('bilibili_open'))
  fullFilm?.addEventListener('auxclick', e => { if (e.button === 1) track('bilibili_open') })
  let reset
  btn.addEventListener('click', async () => {
    const attempted = track('prompt_copy_click')
    let copied = false
    try {
      await navigator.clipboard.writeText(pre.textContent)
      copied = true
    } catch {
      const range = document.createRange()
      range.selectNodeContents(pre)
      const select = window.getSelection()
      select.removeAllRanges()
      select.addRange(range)
    }
    $('span',btn).textContent = copied ? '已复制' : '已选中，请复制'
    if (attempted) track(copied ? 'prompt_copy_success' : 'prompt_copy_fallback')
    clearTimeout(reset)
    reset = setTimeout(() => { $('span',btn).textContent = '复制提示词' }, 2500)
  })
  const popup = $('.lightbox')
  for (const frame of all('.enlarge')) {
    frame.addEventListener('click', e => {
      if (!popup.showModal || e.metaKey || e.ctrlKey) return
      e.preventDefault()
      const image = $('img', popup) || popup.appendChild(new Image())
      image.src = frame.href
      image.alt = $('img',frame).alt
      popup.showModal()
    })
  }
  const motion = $('.loop')
  if (motion) {
    const src = motion.src
    const toggle = $('.still-toggle')
    let playing = true
    function switchLoop(value) {
      playing = value
      motion.src = playing ? src : motion.dataset.poster
      toggle.textContent = playing ? '暂停动图' : '播放动图'
    }
    if (reduced.matches) switchLoop(false)
    toggle.addEventListener('click', () => switchLoop(!playing))
  }
}

for (const dialog of all('dialog')) {
  $('.close',dialog).addEventListener('click', () => dialog.close())
  dialog.addEventListener('click', e => {
    const bounds = dialog.getBoundingClientRect()
    if (e.clientX < bounds.left || e.clientX > bounds.right || e.clientY < bounds.top || e.clientY > bounds.bottom) dialog.close()
  })
  dialog.addEventListener('keydown', e => {
    if (e.key === 'Escape') { e.preventDefault(); dialog.close() }
  })
}
if ($('.cinema')) {
  carousel()
  collection()
  const expiry = $('.deadline')
  if (Date.now() >= Date.parse(expiry.dataset.until)) {
    expiry.textContent = '这张二维码已到期。请查看仓库中的最新入群信息。'
    const link = $('.club .btn')
    link.href = 'https://github.com/AIT-Community/code-to-video/blob/main/README.zh-CN.md#微信交流群'
    link.removeAttribute('download')
    link.textContent = '查看入群信息'
    $('.qr').hidden = true
  }
}
let trackGallery = () => false
try { trackGallery = galleryStats() } catch { /* Statistics must never block the gallery. */ }
if ($('[data-copy]')) detail(trackGallery)
