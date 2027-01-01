import { inject } from "@vercel/analytics"

// The page only, never the query or a share id: whoever has one can open the search.
const pageOnly = (event) => {
  const { origin, pathname } = new URL(event.url)
  return { ...event, url: `${origin}${pathname.replace(/^\/s\/[^/]+/, "/s/[id]")}` }
}

export const countVisits = () => inject({ beforeSend: pageOnly })
