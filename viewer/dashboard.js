// A fixed quote for comparing camera crops without changing any app state.
const prices = [
  2.06, 2.00, 2.00, 1.89, 1.93, 1.91, 2.10, 2.33, 2.49, 2.50, 2.36, 2.30,
  2.23, 2.22, 2.30, 2.47, 2.53, 2.56, 2.51, 2.41, 2.28, 2.30, 2.23, 2.14,
]

// PriceCurve's hourly bars, axis gutter and 24 dp label strip.
function priceCurve() {
  const gutter = 32, height = 159, step = (347 - gutter) / prices.length
  const ticks = [0.6, 1.2, 1.8, 2.4].map(value => {
    const y = height * (1 - value / 3)
    return `<text y="${y + 4}" font-size="11">${value.toFixed(2).replace('.', ',')}</text>
      <path d="M${gutter} ${y}H347" stroke="currentColor" opacity=".16"/>`
  })
  const bars = prices.map((price, hour) => {
    const x = gutter + step * (hour + .5), h = height * price / 3
    const opacity = hour < 17 ? .38 : hour === 17 ? 1 : .77
    const label = hour % 2 ? '' :
      `<text x="${x}" y="177" text-anchor="middle" font-size="12">${String(hour).padStart(2, '0')}</text>`
    return `<rect x="${x - .423 * step}" y="${height - h}" width="${.846 * step}" height="${h}"
      rx="${step / 2}" fill="var(--accent)" opacity="${opacity}"/>${label}`
  })
  return `<svg viewBox="0 0 347 183" fill="currentColor">${ticks.join('')}${bars.join('')}</svg>`
}

// Simplified versions of the app's 24 dp vector drawables.
function glyph(path, size, filled = false) {
  const paint = filled ? 'fill="currentColor"' :
    'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
  return `<svg width="${size}em" height="${size}em" viewBox="0 0 24 24"><path d="${path}" ${paint}/></svg>`
}

export function createDashboard() {
  const overlay = document.createElement('div')
  overlay.className = 'dashboard'
  overlay.setAttribute('aria-hidden', 'true')
  const bars = 'M4 9h3.67v11H4zM10.17 4h3.66v16h-3.66zM16.33 13H20v7h-3.67z'
  const unit = 'kr/kWh'
  overlay.innerHTML = `
    <div class="dash-screen">
      <div class="dash-status">
        <span>5:24</span>
        <svg width="78em" viewBox="0 0 78 14" fill="currentColor">
          <path d="M1 12V9M6 12V6M11 12V4M16 12V2" stroke="currentColor" stroke-linecap="round" stroke-width="2.5" opacity=".48"/>
          <path d="M1 12V9M6 12V6M24 5q7-6 14 0m-11 3q4-3 8 0m-4 4v-.4" fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="2.5"/>
          <rect x="46" y=".5" width="24" height="13" rx="4" fill="#19c953"/>
          <path d="M74 1l-6 7h4l-1 5 6-7h-4z"/>
        </svg>
      </div>
      <div class="dash-header">
        <div class="dash-glass dash-market">
          <span>Norway</span>${glyph('M9 6l6 6-6 6', 13)}<span>NO1</span>
        </div>
        <div class="dash-glass dash-atlas">
          ${glyph('M12 2.5a9.5 9.5 0 1 0 .01 0M12 2.5c-5 4.6-5 14.4 0 19 5-4.6 5-14.4 0-19M3 9h18M3 15h18', 20)}
          <span>Europe</span>
        </div>
        <div class="dash-glass dash-settings">
          ${glyph('M3 6h10v2H3zM17 6h4v2h-4zM13 4h3v6h-3zM3 16h4v2H3zM11 16h10v2H11zM8 14h3v6H8z', 22, true)}
        </div>
      </div>
      <div class="dash-price-label">Current price</div>
      <div class="dash-price"><strong>2,56</strong><span>${unit}</span></div>
      <div class="dash-glass dash-time"><span>5:15 PM – 5:30 PM</span>${glyph('M7 9l5 5 5-5', 19)}</div>
      <div class="dash-glass dash-curve">
        <div>${glyph(bars, 22, true)}<span>Price curve</span><span>${unit}</span></div>
        ${priceCurve()}
      </div>
      <div class="dash-glass dash-dock">
        <div>${glyph(bars, 25.3, true)}</div>
        <div>${glyph('M12 3a9 9 0 1 1-.01 0M12 7v5l3.5 2', 21.4)}</div>
        <div>${glyph('M6 5H18Q20 5 20 7V18Q20 20 18 20H6Q4 20 4 18V7Q4 5 6 5ZM8 3V7M16 3V7M4 10H20M8 14H10M14 14H16M8 17H10', 21.4)}</div>
      </div>
      <div class="dash-gesture"></div>
    </div>`
  return overlay
}
