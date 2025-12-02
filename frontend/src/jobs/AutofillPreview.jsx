import React, { useEffect, useState } from 'react'
import axios from 'axios'

const API_BASE = '/api'

const AutofillPreview = ({ jobId, profileId }) => {
  const [preview, setPreview] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!profileId) return
    axios
      .post(`${API_BASE}/autofill-preview`, { job_id: jobId, profile_id: Number(profileId) })
      .then(({ data }) => {
        setPreview(data)
        setError('')
      })
      .catch((err) => {
        setError(err.response?.data?.detail || 'Could not generate preview')
        setPreview(null)
      })
  }, [jobId, profileId])

  if (error) return <p className="error">{error}</p>
  if (!preview) return null

  return (
    <div className="autofill">
      <h3>Autofill Preview</h3>
      <p className="job-meta">
        {preview.municipality} · {preview.system_type || 'form'}
      </p>
      <h4>Profile fields</h4>
      <pre>{JSON.stringify(preview.profile_fields, null, 2)}</pre>
      <h4>Form fill mapping</h4>
      {Object.keys(preview.form_fill || {}).length ? (
        <pre>{JSON.stringify(preview.form_fill, null, 2)}</pre>
      ) : (
        <p>No specific field mapping; use profile fields.</p>
      )}
    </div>
  )
}

export default AutofillPreview
