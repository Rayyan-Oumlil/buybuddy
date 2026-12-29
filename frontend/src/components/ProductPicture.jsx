import { useState } from "react"
import { Tag } from "./Logo"

const ART = {
  headphones: (
    <>
      <path d="M22 62V50a28 28 0 0 1 56 0v12" fill="none" stroke="#23231F" strokeWidth="7" strokeLinecap="round" />
      <rect x="14" y="54" width="20" height="34" rx="10" fill="#0B6B45" />
      <rect x="66" y="54" width="20" height="34" rx="10" fill="#0B6B45" />
      <rect x="28" y="58" width="9" height="26" rx="4.5" fill="#23231F" />
      <rect x="63" y="58" width="9" height="26" rx="4.5" fill="#23231F" />
    </>
  ),
  laptop: (
    <>
      <rect x="18" y="20" width="64" height="44" rx="5" fill="#23231F" />
      <rect x="23" y="25" width="54" height="34" rx="2" fill="#9ED3B5" />
      <path d="M6 68h88l-5 9a5 5 0 0 1-4 2H15a5 5 0 0 1-4-2z" fill="#B9B9B1" />
    </>
  ),
  phone: (
    <>
      <rect x="30" y="8" width="40" height="84" rx="9" fill="#23231F" />
      <rect x="34" y="13" width="32" height="74" rx="5" fill="#9ED3B5" />
      <rect x="43" y="16" width="14" height="4" rx="2" fill="#23231F" />
    </>
  ),
}

export const Art = ({ kind, size }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden="true">
    {ART[kind]}
  </svg>
)

// The shop's photo when there is one; a drawing for examples; the logo when there is neither.
export const ProductPicture = ({ image, art, size }) => {
  const [broken, setBroken] = useState(false)
  if (art) return <Art kind={art} size={size} />
  if (image && !broken) return <img src={image} alt="" loading="lazy" onError={() => setBroken(true)} />
  return <Tag size={Math.round(size * 0.6)} fill="#CFCFC8" />
}
