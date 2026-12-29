// There are no accounts: the ids of the searches made in this browser are kept here.
const OWN = "buybuddy.sessions"
const CURRENT = "buybuddy.current"

export const ownSessions = () => {
  try {
    return JSON.parse(localStorage.getItem(OWN)) || []
  } catch {
    return []
  }
}

export const rememberSession = (id) => {
  localStorage.setItem(OWN, JSON.stringify([id, ...ownSessions().filter((other) => other !== id)].slice(0, 30)))
}

export const forgetSession = (id) => {
  localStorage.setItem(OWN, JSON.stringify(ownSessions().filter((other) => other !== id)))
}

// The open search belongs to one tab, so a reload brings it back there.
export const currentSession = () => sessionStorage.getItem(CURRENT)
export const setCurrentSession = (id) => (id ? sessionStorage.setItem(CURRENT, id) : sessionStorage.removeItem(CURRENT))
