(function () {
  const containerId = 'ct-jobs-widget'
  const target = document.getElementById(containerId)
  if (!target) return

  const style = document.createElement('style')
  style.innerHTML = `
    #${containerId} {
      font-family: Inter, system-ui, sans-serif;
      border: 1px solid #e2e8f0;
      padding: 12px;
      border-radius: 12px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
      max-width: 720px;
    }
    #${containerId} .cj-job { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e2e8f0; }
    #${containerId} .cj-job:last-child { border-bottom: 0; }
    #${containerId} h3 { margin: 0 0 8px 0; }
    #${containerId} .cj-meta { color: #475569; font-size: 14px; }
    #${containerId} .cj-link { color: #2563eb; text-decoration: none; font-weight: 600; }
    #${containerId} input { width: 100%; padding: 8px; border: 1px solid #cbd5e1; border-radius: 8px; margin-bottom: 8px; }
  `
  document.head.appendChild(style)

  target.innerHTML = '<h3>CT Municipal Jobs</h3><input id="cj-filter" placeholder="Search jobs" /><div id="cj-list">Loading...</div><p style="font-size: 13px;">Full experience: <a class="cj-link" href="/" target="_blank">Open app</a></p>'

  const listEl = document.getElementById('cj-list')
  const filterInput = document.getElementById('cj-filter')
  let jobs = []

  const render = () => {
    const keyword = filterInput.value.toLowerCase()
    const filtered = jobs.filter((job) => job.title.toLowerCase().includes(keyword))
    if (!filtered.length) {
      listEl.innerHTML = '<p>No jobs found.</p>'
      return
    }
    listEl.innerHTML = filtered
      .slice(0, 10)
      .map(
        (job) => `<div class="cj-job"><div><div>${job.title}</div><div class="cj-meta">${
          job.municipality?.name || ''
        }</div></div><a class="cj-link" href="/" target="_blank">View</a></div>`
      )
      .join('')
  }

  fetch('/api/jobs')
    .then((res) => res.json())
    .then((data) => {
      jobs = data
      render()
    })
    .catch(() => {
      listEl.innerHTML = '<p>Unable to load jobs right now.</p>'
    })

  filterInput.addEventListener('input', render)
})()
