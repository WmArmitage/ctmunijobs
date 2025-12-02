import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Routes, Route, Link, NavLink } from 'react-router-dom'
import App from './App'
import ProfileEditor from './profile/ProfileEditor'
import JobBrowser from './jobs/JobBrowser'
import './styles.css'

const RootLayout = () => {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <header className="topbar">
          <h1>CT Municipal Jobs</h1>
          <nav>
            <NavLink to="/" end>
              Jobs
            </NavLink>
            <NavLink to="/profile">Profile</NavLink>
          </nav>
        </header>
        <main className="content">
          <Routes>
            <Route path="/" element={<JobBrowser />} />
            <Route path="/profile" element={<ProfileEditor />} />
            <Route path="*" element={<App />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <RootLayout />
  </React.StrictMode>
)
