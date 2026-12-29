import { useCallback, useEffect, useState } from "react"

import { api } from "@/lib/api"
import { ownSessions } from "@/lib/ownSessions"

// "email" is undefined until the server answers, then null when signed out.
export const useAccount = () => {
  const [email, setEmail] = useState(undefined)
  const [google, setGoogle] = useState(false)
  const [recoveryCode, setRecoveryCode] = useState(null)

  useEffect(() => {
    // Google sends a visitor back to /welcome: the searches made in this browser join the account first.
    const arrived =
      window.location.pathname === "/welcome"
        ? api("/account/searches", { method: "POST", body: { sessions: ownSessions() } }).catch((error) =>
            console.error("Searches could not join the account:", error)
          )
        : Promise.resolve()
    arrived
      .then(() => api("/account"))
      .then((account) => {
        setGoogle(account.google)
        setEmail(account.email)
      })
      .catch((error) => {
        console.error("Account check failed:", error)
        setEmail(null)
      })
  }, [])

  // Signing up, signing in and recovering all end signed in, and bring along the searches made in this browser.
  const enter = useCallback(async (path, form) => {
    const account = await api(`/account${path}`, { method: "POST", body: { ...form, sessions: ownSessions() } })
    setRecoveryCode(account.recovery_code ?? null)
    setGoogle(false)
    setEmail(account.email)
  }, [])

  const leave = useCallback(async (path, body = {}) => {
    await api(`/account${path}`, { method: "POST", body })
    setRecoveryCode(null)
    setEmail(null)
  }, [])

  const changePassword = useCallback((form) => api("/account/password", { method: "POST", body: form }), [])
  const codeSaved = useCallback(() => setRecoveryCode(null), [])

  return { email, google, recoveryCode, codeSaved, enter, leave, changePassword }
}
