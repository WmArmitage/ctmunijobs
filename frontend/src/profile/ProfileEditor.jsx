import React, { useState } from 'react'
import axios from 'axios'

const API_BASE = '/api'

const ProfileEditor = () => {
  const [profileId, setProfileId] = useState(null)
  const [form, setForm] = useState({
    email: '',
    name_first: '',
    name_last: '',
    phone: '',
    address_line1: '',
    address_line2: '',
    city: '',
    state: 'CT',
    zip: '',
    work_history_json: [],
    education_history_json: [],
    licenses_certifications_json: [],
    extra_fields_json: {}
  })
  const [status, setStatus] = useState('')

  const updateField = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    const { data } = await axios.post(`${API_BASE}/profile`, form)
    setProfileId(data.id)
    setStatus('Profile saved! Use this id to generate previews.')
  }

  return (
    <div className="card">
      <h2>Profile Editor</h2>
      <form onSubmit={handleSubmit} className="form-grid">
        <div className="field">
          <label>Email</label>
          <input value={form.email} onChange={(e) => updateField('email', e.target.value)} required />
        </div>
        <div className="field">
          <label>First Name</label>
          <input value={form.name_first} onChange={(e) => updateField('name_first', e.target.value)} required />
        </div>
        <div className="field">
          <label>Last Name</label>
          <input value={form.name_last} onChange={(e) => updateField('name_last', e.target.value)} required />
        </div>
        <div className="field">
          <label>Phone</label>
          <input value={form.phone} onChange={(e) => updateField('phone', e.target.value)} />
        </div>
        <div className="field">
          <label>Address 1</label>
          <input value={form.address_line1} onChange={(e) => updateField('address_line1', e.target.value)} />
        </div>
        <div className="field">
          <label>Address 2</label>
          <input value={form.address_line2} onChange={(e) => updateField('address_line2', e.target.value)} />
        </div>
        <div className="field">
          <label>City</label>
          <input value={form.city} onChange={(e) => updateField('city', e.target.value)} />
        </div>
        <div className="field">
          <label>State</label>
          <input value={form.state} onChange={(e) => updateField('state', e.target.value)} />
        </div>
        <div className="field">
          <label>Zip</label>
          <input value={form.zip} onChange={(e) => updateField('zip', e.target.value)} />
        </div>
        <div className="field full">
          <label>Work History (JSON)</label>
          <textarea
            value={JSON.stringify(form.work_history_json)}
            onChange={(e) => updateField('work_history_json', JSON.parse(e.target.value || '[]'))}
          />
        </div>
        <div className="field full">
          <label>Education History (JSON)</label>
          <textarea
            value={JSON.stringify(form.education_history_json)}
            onChange={(e) => updateField('education_history_json', JSON.parse(e.target.value || '[]'))}
          />
        </div>
        <div className="field full">
          <label>Licenses/Certifications (JSON)</label>
          <textarea
            value={JSON.stringify(form.licenses_certifications_json)}
            onChange={(e) => updateField('licenses_certifications_json', JSON.parse(e.target.value || '[]'))}
          />
        </div>
        <div className="field full">
          <label>Extra Fields (JSON)</label>
          <textarea
            value={JSON.stringify(form.extra_fields_json)}
            onChange={(e) => updateField('extra_fields_json', JSON.parse(e.target.value || '{}'))}
          />
        </div>
        <button type="submit" className="primary">Save Profile</button>
      </form>
      {status && <p>{status}</p>}
      {profileId && <p>Your profile id: {profileId}</p>}
    </div>
  )
}

export default ProfileEditor
