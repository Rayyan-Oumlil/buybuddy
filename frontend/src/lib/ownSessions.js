const KEY = "buybuddy.sessions"

export const ownSessions = () => {
  try {
    return JSON.parse(localStorage.getItem(KEY)) || []
  } catch {
    return []
  }
}

export const rememberSession = (id) => {
  localStorage.setItem(KEY, JSON.stringify([id, ...ownSessions().filter((other) => other !== id)].slice(0, 30)))
}
