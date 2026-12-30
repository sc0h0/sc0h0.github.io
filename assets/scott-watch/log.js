// Commits by GITHUB_TOKEN don't trigger a legacy Pages rebuild. Keep the
// last Jekyll snapshot on screen until a newer Git log has been validated.
(async () => {
  const tbody = document.querySelector('#scott-watch tbody')
  const note = document.getElementById('sw-note')
  if (!tbody || !note) return
  const site = {agent:'Still there', other:'Looks different', unknown:'Couldn’t tell'}
  const registry = {registered:'No. Registered.', possible:'Maybe. Check now.', unknown:'Couldn’t tell'}
  const date = new Intl.DateTimeFormat('en-AU', {day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})
  try {
    const url = 'https://raw.githubusercontent.com/sc0h0/sc0h0.github.io/main/_data/scott_watch.json'
    const res = await fetch(url, {credentials:'omit', referrerPolicy:'no-referrer', signal:AbortSignal.timeout(10000)})
    if (!res.ok) throw Error()
    const rows = await res.json()
    if (!Array.isArray(rows) || !rows.length || rows.length < tbody.rows.length) throw Error()
    const fragment = document.createDocumentFragment()
    let previous = ''
    rows.forEach(({day, time, site: page, registry: status}, i) => {
      if (!/^\d{4}-\d\d-\d\d$/.test(day) || day <= previous || !/^\d\d:\d\d$/.test(time)
          || !Object.hasOwn(site, page) || !Object.hasOwn(registry, status)) throw Error()
      previous = day
      const row = document.createElement('tr')
      row.dataset.date = day
      const number = document.createElement('th')
      number.scope = 'row'
      number.textContent = i + 1
      row.append(number)
      const when = row.insertCell()
      const clock = document.createElement('small')
      clock.textContent = time
      when.append(date.format(new Date(day)) + ' ', clock)
      row.insertCell().textContent = site[page]
      row.insertCell().textContent = registry[status]
      fragment.prepend(row)
    })
    tbody.replaceChildren(fragment)
    if (Date.now() - Date.parse(previous) > 48 * 3600000) throw Error()
  } catch {
    note.textContent = 'This copy may be out of date. Check the Git history above for the latest result.'
    note.hidden = false
  }
})()
