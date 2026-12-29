// Failures carry a code that the texts know: the server's own ("daily_limit"), or "offline".
export const api = async (path, { method = "GET", body, params } = {}) => {
  const query = params ? `?${new URLSearchParams(params)}` : ""
  let response
  try {
    response = await fetch(`/api/v1${path}${query}`, {
      method,
      headers: body && { "Content-Type": "application/json" },
      body: body && JSON.stringify(body),
      signal: AbortSignal.timeout(90000),
    })
  } catch (cause) {
    throw Object.assign(new Error("No answer from the server", { cause }), { code: "offline" })
  }
  if (response.ok) return response.status === 204 ? null : response.json()
  const { detail } = await response.json().catch(() => ({}))
  throw Object.assign(new Error(`Request failed (${response.status})`), { code: String(detail) })
}
