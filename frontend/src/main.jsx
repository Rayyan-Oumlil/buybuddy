import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import { countVisits } from './lib/analytics'
import { language, t } from './lib/text'
import './index.css'

document.documentElement.lang = language
document.title = `BuyBuddy — ${t.tagline}`
if (import.meta.env.PROD) countVisits()

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
