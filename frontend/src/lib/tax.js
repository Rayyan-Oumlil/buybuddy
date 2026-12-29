import { formatLike } from "./format.js"

// Sales taxes on most products, in percent: GST or HST, plus the province's own.
export const RATES = { AB: 5, BC: 12, MB: 12, NB: 15, NL: 15, NS: 14, NT: 5, NU: 5, ON: 13, PE: 15, QC: 14.975, SK: 11, YT: 5 }

/** The price with tax, written like the shop's own price. */
export const withTax = ({ amount, price }, province) => formatLike(amount * (1 + RATES[province] / 100), price)
