import React, { useEffect, useState } from 'react'
import axios from 'axios'
import AutofillPreview from './AutofillPreview'

const API_BASE = '/api'

const JobBrowser = () => {
  const [jobs, setJobs] = useState([])
  const [municipalities, setMunicipalities] = useState([])
  const [selectedJob, setSelectedJob] = useState(null)
  const [filters, setFilters] = useState({ municipality_id: '', keyword: '', employment_type: '' })
  const [profileId, setProfileId] = useState('')

  const loadJobs = async () => {
    const params = {}
    if (filters.municipality_id) params.municipality_id = filters.municipality_id
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.employment_type) params.employment_type = filters.employment_type
    const { data } = await axios.get(`${API_BASE}/jobs`, { params })
    setJobs(data)
    if (data.length && !selectedJob) setSelectedJob(data[0])
  }

  useEffect(() => {
    axios.get(`${API_BASE}/municipalities`).then(({ data }) => setMunicipalities(data))
  }, [])

  useEffect(() => {
    loadJobs()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters.municipality_id, filters.keyword, filters.employment_type])

  return (
    <div className="grid two-col">
      <div>
        <div className="filters card">
          <div className="field">
            <label>Municipality</label>
            <select
              value={filters.municipality_id}
              onChange={(e) => setFilters({ ...filters, municipality_id: e.target.value })}
            >
              <option value="">All</option>
              {municipalities.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Keyword</label>
            <input
              type="text"
              value={filters.keyword}
              onChange={(e) => setFilters({ ...filters, keyword: e.target.value })}
              placeholder="Search titles or departments"
            />
          </div>
          <div className="field">
            <label>Employment Type</label>
            <select
              value={filters.employment_type}
              onChange={(e) => setFilters({ ...filters, employment_type: e.target.value })}
            >
              <option value="">All</option>
              <option value="full-time">Full-time</option>
              <option value="part-time">Part-time</option>
              <option value="temp">Temporary</option>
              <option value="other">Other</option>
            </select>
          </div>
        </div>
        <div className="list card">
          {jobs.map((job) => (
            <div
              key={job.id}
              className={`job-row ${selectedJob?.id === job.id ? 'active' : ''}`}
              onClick={() => setSelectedJob(job)}
            >
              <div>
                <div className="job-title">{job.title}</div>
                <div className="job-meta">
                  {job.municipality?.name || 'Unknown'} · {job.department || 'General'}
                </div>
              </div>
              <div className="job-type">{job.employment_type || 'N/A'}</div>
            </div>
          ))}
          {!jobs.length && <p>No jobs found. Try updating your filters.</p>}
        </div>
      </div>
      <div>
        {selectedJob ? (
          <div className="card">
            <h2>{selectedJob.title}</h2>
            <p className="job-meta">
              {selectedJob.municipality?.name} · {selectedJob.department || 'General'}
            </p>
            {selectedJob.description_text && <p>{selectedJob.description_text}</p>}
            {selectedJob.apply_url && (
              <p>
                <a href={selectedJob.apply_url} target="_blank" rel="noreferrer">
                  Apply / View Posting
                </a>
              </p>
            )}
            <div className="field">
              <label>Profile ID for preview</label>
              <input
                type="number"
                placeholder="Enter profile id"
                value={profileId}
                onChange={(e) => setProfileId(e.target.value)}
              />
            </div>
            {profileId && <AutofillPreview jobId={selectedJob.id} profileId={profileId} />}
          </div>
        ) : (
          <div className="card">Select a job to view details.</div>
        )}
      </div>
    </div>
  )
}

export default JobBrowser
