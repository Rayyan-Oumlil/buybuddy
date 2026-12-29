import { useSyncExternalStore } from "react"

import { RATES } from "@/lib/tax"

const KEY = "buybuddy.province"
const listeners = new Set()

const subscribe = (listener) => {
  listeners.add(listener)
  return () => listeners.delete(listener)
}
const stored = () => localStorage.getItem(KEY)

export const setProvince = (province) => {
  if (province) localStorage.setItem(KEY, province)
  else localStorage.removeItem(KEY)
  listeners.forEach((listener) => listener())
}

/** The province whose taxes are shown everywhere, or null for prices before tax. */
export const useProvince = () => {
  const province = useSyncExternalStore(subscribe, stored)
  return province in RATES ? province : null
}
