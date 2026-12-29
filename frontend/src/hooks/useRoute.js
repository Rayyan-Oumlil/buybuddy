import { useCallback, useEffect, useState } from "react"

export const useRoute = () => {
  const [path, setPath] = useState(window.location.pathname)

  useEffect(() => {
    const sync = () => setPath(window.location.pathname)
    window.addEventListener("popstate", sync)
    return () => window.removeEventListener("popstate", sync)
  }, [])

  const go = useCallback((next) => {
    if (next !== window.location.pathname) window.history.pushState(null, "", next)
    setPath(next)
    window.scrollTo(0, 0)
  }, [])

  return [path, go]
}
