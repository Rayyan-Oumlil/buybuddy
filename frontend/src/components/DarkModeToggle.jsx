import { Moon, Sun } from "lucide-react"
import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"

export const DarkModeToggle = () => {
  // Désactiver le mode sombre - toujours en mode clair
  const [isDark, setIsDark] = useState(false)

  useEffect(() => {
    // Toujours forcer le mode clair
    document.documentElement.classList.remove("dark")
    localStorage.setItem("theme", "light")
  }, [])

  const toggleTheme = () => {
    // Ne rien faire - pas de transition, toujours en mode clair
    // On peut garder la fonction vide ou la supprimer
  }

  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={toggleTheme}
      className="hover:bg-sidebar-accent transition-colors"
      aria-label="Changer le thème"
    >
      {isDark ? (
        <Sun className="w-5 h-5" />
      ) : (
        <Moon className="w-5 h-5" />
      )}
    </Button>
  )
}
