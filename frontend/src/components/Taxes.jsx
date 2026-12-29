import { setProvince, useProvince } from "@/hooks/useProvince"
import { RATES, withTax } from "@/lib/tax"
import { language, t } from "@/lib/text"

const provinces = Object.keys(RATES).sort((a, b) => t.provinces[a].localeCompare(t.provinces[b], language))

export const TaxPicker = () => {
  const province = useProvince()
  return (
    <div className="tax">
      <label>
        {t.tax}
        <select value={province ?? ""} onChange={(event) => setProvince(event.target.value)}>
          <option value="">{t.beforeTax}</option>
          {provinces.map((code) => (
            <option key={code} value={code}>{t.provinces[code]}</option>
          ))}
        </select>
      </label>
      {province && <span className="m">{t.taxNote(new Intl.NumberFormat(language, { maximumFractionDigits: 3 }).format(RATES[province]))}</span>}
    </div>
  )
}

export const WithTax = ({ offer, country }) => {
  const province = useProvince()
  if (country !== "ca" || !province) return null
  return <div className="m total">{t.withTax(withTax(offer, province))}</div>
}
