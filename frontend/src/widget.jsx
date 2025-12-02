import React, { useEffect, useState } from 'react'
import ReactDOM from 'react-dom/client'
import axios from 'axios'
import './styles.css'

const Widget = () => {
  const [jobs, setJobs] = useState([])
  const [keyword, setKeyword] = useState('')

  useEffect(() => {
    axios.get('/api/jobs').then(({ data }) => setJobs(data.slice(0, 8)))
  }, [])

  const filtered = jobs.filter((job) => job.title.toLowerCase().includes(keyword.toLowerCase()))

  return (
    <div className="card">
      <h2>CT Municipal Jobs</h2>
      <p className="job-meta">Powered by your hosted backend</p>
      <div className="field">
        <label>Search</label>
        <input value={keyword} onChange={(e) => setKeyword(e.target.value)} placeholder="Police, finance, parks..." />
      </div>
      <div className="list">
        {filtered.map((job) => (
          <div key={job.id} className="job-row">
            <div>
              <div className="job-title">{job.title}</div>
              <div className="job-meta">{job.municipality?.name || 'Municipality'}</div>
            </div>
            <a href={`/`} className="job-type">
              View
            </a>
          </div>
        ))}
        {!filtered.length && <p>No jobs yet. Check back soon!</p>}
      </div>
      <p style={{ marginTop: '12px', fontSize: '14px' }}>
        Want full search + autofill? <a href="/">Open the full app</a>
      </p>
    </div>
  )
}

ReactDOM.createRoot(document.getElementById('widget-root')).render(
  <React.StrictMode>
    <Widget />
  </React.StrictMode>
)
