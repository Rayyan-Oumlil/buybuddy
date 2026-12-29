import { t } from "@/lib/text"

const EYES = {
  wink: <path d="M39 38q3.5-4.5 7 0" />,
  look: <circle cx="43" cy="37" r="3.4" fill="currentColor" stroke="none" />,
  sleep: <path d="M39 38h7" />,
}

export const Tag = ({ size = 34, mood = "wink", fill = "#0B6B45", ink = "#fff" }) => (
  <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
    <g transform="rotate(-38 32 34)">
      <path d="M32 6l18 16v30a7 7 0 0 1-7 7H21a7 7 0 0 1-7-7V22z" fill={fill} stroke={fill} strokeWidth="5" strokeLinejoin="round" />
      <circle cx="32" cy="19" r="4.2" fill={ink} />
    </g>
    <g className={mood === "look" ? "look" : undefined} color={ink} fill="none" stroke={ink} strokeWidth="3.6" strokeLinecap="round">
      {mood === "sleep" ? <path d="M26 38h7" /> : <circle cx="30" cy="37" r="3.4" fill={ink} stroke="none" />}
      {EYES[mood]}
      <path d="M31 46q6 6 13-1" />
    </g>
  </svg>
)

export const Logo = ({ onClick }) => (
  <button className="logo" onClick={onClick} aria-label={t.home}>
    <Tag />
    <span>
      buy<span className="g">buddy</span>
    </span>
  </button>
)
