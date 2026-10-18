import { useState } from "react"
import { ArrowLeft, User, Mail, CreditCard, Settings, Crown, Check } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { ScrollArea } from "@/components/ui/scroll-area"

export const ProfilePage = ({ onBack }) => {
  const [isEditing, setIsEditing] = useState(false)
  const [subscriptionType, setSubscriptionType] = useState("personal") // "personal" or "pro"
  const [formData, setFormData] = useState({
    firstName: "Rayyan",
    lastName: "Oumlil",
    email: "rayyanoumlil@gmail.com",
    phone: "",
    address: "",
    city: "",
    country: ""
  })

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handleSave = () => {
    // TODO: Save to backend
    setIsEditing(false)
  }

  const handleCancel = () => {
    setIsEditing(false)
    // TODO: Reset form data from backend
  }

  return (
    <div className="h-screen w-full bg-background overflow-hidden flex flex-col">
      {/* Header */}
      <div className="border-b border-border bg-background/95 backdrop-blur-sm px-6 py-4">
        <div className="flex items-center gap-4">
          <Button
            variant="ghost"
            size="icon"
            onClick={onBack}
            className="hover:bg-sidebar-accent"
          >
            <ArrowLeft className="w-5 h-5" />
          </Button>
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-full bg-blue-600 flex items-center justify-center">
              <span className="text-white font-semibold text-lg">RO</span>
            </div>
            <div>
              <h1 className="text-xl font-semibold text-foreground">User Profile</h1>
              <p className="text-sm text-muted-foreground">Manage your account settings</p>
            </div>
          </div>
        </div>
      </div>

      <ScrollArea className="flex-1">
        <div className="max-w-4xl mx-auto px-6 py-8">
          {/* Personal Information Section */}
          <div className="bg-card rounded-lg border border-border p-6 mb-6">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <User className="w-5 h-5 text-foreground" />
                <h2 className="text-lg font-semibold text-foreground">Personal Information</h2>
              </div>
              {!isEditing ? (
                <Button
                  onClick={() => setIsEditing(true)}
                  className="bg-blue-600 hover:bg-blue-700 text-white"
                >
                  Edit
                </Button>
              ) : (
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    onClick={handleCancel}
                    className="border-gray-300"
                  >
                    Cancel
                  </Button>
                  <Button
                    onClick={handleSave}
                    className="bg-blue-600 hover:bg-blue-700 text-white"
                  >
                    Save
                  </Button>
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-foreground mb-2 block">
                  First Name
                </label>
                {isEditing ? (
                  <Input
                    value={formData.firstName}
                    onChange={(e) => handleInputChange("firstName", e.target.value)}
                    className="bg-background border-border"
                  />
                ) : (
                  <p className="text-foreground py-2">{formData.firstName || "—"}</p>
                )}
              </div>

              <div>
                <label className="text-sm font-medium text-foreground mb-2 block">
                  Last Name
                </label>
                {isEditing ? (
                  <Input
                    value={formData.lastName}
                    onChange={(e) => handleInputChange("lastName", e.target.value)}
                    className="bg-background border-border"
                  />
                ) : (
                  <p className="text-foreground py-2">{formData.lastName || "—"}</p>
                )}
              </div>

              <div>
                <label className="text-sm font-medium text-foreground mb-2 block flex items-center gap-2">
                  <Mail className="w-4 h-4" />
                  Email
                </label>
                {isEditing ? (
                  <Input
                    type="email"
                    value={formData.email}
                    onChange={(e) => handleInputChange("email", e.target.value)}
                    className="bg-background border-border"
                  />
                ) : (
                  <p className="text-foreground py-2">{formData.email || "—"}</p>
                )}
              </div>

              <div>
                <label className="text-sm font-medium text-foreground mb-2 block">
                  Phone
                </label>
                {isEditing ? (
                  <Input
                    type="tel"
                    value={formData.phone}
                    onChange={(e) => handleInputChange("phone", e.target.value)}
                    placeholder="+1 (555) 000-0000"
                    className="bg-background border-border"
                  />
                ) : (
                  <p className="text-foreground py-2">{formData.phone || "—"}</p>
                )}
              </div>

              <div>
                <label className="text-sm font-medium text-foreground mb-2 block">
                  Address
                </label>
                {isEditing ? (
                  <Input
                    value={formData.address}
                    onChange={(e) => handleInputChange("address", e.target.value)}
                    placeholder="123 Main St"
                    className="bg-background border-border"
                  />
                ) : (
                  <p className="text-foreground py-2">{formData.address || "—"}</p>
                )}
              </div>

              <div>
                <label className="text-sm font-medium text-foreground mb-2 block">
                  City
                </label>
                {isEditing ? (
                  <Input
                    value={formData.city}
                    onChange={(e) => handleInputChange("city", e.target.value)}
                    placeholder="Montreal"
                    className="bg-background border-border"
                  />
                ) : (
                  <p className="text-foreground py-2">{formData.city || "—"}</p>
                )}
              </div>

              <div>
                <label className="text-sm font-medium text-foreground mb-2 block">
                  Country
                </label>
                {isEditing ? (
                  <Input
                    value={formData.country}
                    onChange={(e) => handleInputChange("country", e.target.value)}
                    placeholder="Canada"
                    className="bg-background border-border"
                  />
                ) : (
                  <p className="text-foreground py-2">{formData.country || "—"}</p>
                )}
              </div>
            </div>
          </div>

          {/* Subscription Section */}
          <div className="bg-card rounded-lg border border-border p-6 mb-6">
            <div className="flex items-center gap-3 mb-6">
              <Crown className="w-5 h-5 text-foreground" />
              <h2 className="text-lg font-semibold text-foreground">Subscription</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Personal Plan */}
              <div
                className={`border-2 rounded-lg p-6 cursor-pointer transition-all ${
                  subscriptionType === "personal"
                    ? "border-blue-600 bg-blue-50 dark:bg-blue-950/20"
                    : "border-border hover:border-gray-300"
                }`}
                onClick={() => setSubscriptionType("personal")}
              >
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-foreground">Personal</h3>
                  {subscriptionType === "personal" && (
                    <div className="w-6 h-6 rounded-full bg-blue-600 flex items-center justify-center">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  )}
                </div>
                <p className="text-2xl font-bold text-foreground mb-2">Free</p>
                <ul className="space-y-2 text-sm text-muted-foreground">
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Basic product search</span>
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Up to 10 searches per day</span>
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Price comparison</span>
                  </li>
                </ul>
              </div>

              {/* Pro Plan */}
              <div
                className={`border-2 rounded-lg p-6 cursor-pointer transition-all ${
                  subscriptionType === "pro"
                    ? "border-blue-600 bg-blue-50 dark:bg-blue-950/20"
                    : "border-border hover:border-gray-300"
                }`}
                onClick={() => setSubscriptionType("pro")}
              >
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Crown className="w-5 h-5 text-yellow-500" />
                    <h3 className="text-lg font-semibold text-foreground">Pro</h3>
                  </div>
                  {subscriptionType === "pro" && (
                    <div className="w-6 h-6 rounded-full bg-blue-600 flex items-center justify-center">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  )}
                </div>
                <p className="text-2xl font-bold text-foreground mb-2">
                  $9.99<span className="text-sm font-normal text-muted-foreground">/month</span>
                </p>
                <ul className="space-y-2 text-sm text-muted-foreground">
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Unlimited searches</span>
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Advanced filters</span>
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Priority support</span>
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Export search results</span>
                  </li>
                  <li className="flex items-center gap-2">
                    <Check className="w-4 h-4 text-blue-600" />
                    <span>Price alerts</span>
                  </li>
                </ul>
              </div>
            </div>

            <div className="mt-6 pt-6 border-t border-border">
              {subscriptionType === "pro" && subscriptionType !== "personal" ? (
                <Button className="w-full bg-blue-600 hover:bg-blue-700 text-white">
                  <CreditCard className="w-4 h-4 mr-2" />
                  Upgrade to Pro
                </Button>
              ) : subscriptionType === "personal" ? (
                <Button
                  variant="outline"
                  className="w-full border-gray-300"
                  onClick={() => setSubscriptionType("pro")}
                >
                  Switch to Pro Plan
                </Button>
              ) : null}
            </div>
          </div>

          {/* Settings Section */}
          <div className="bg-card rounded-lg border border-border p-6">
            <div className="flex items-center gap-3 mb-6">
              <Settings className="w-5 h-5 text-foreground" />
              <h2 className="text-lg font-semibold text-foreground">Settings</h2>
            </div>

            <div className="space-y-4">
              <div className="flex items-center justify-between py-3 border-b border-border">
                <div>
                  <p className="font-medium text-foreground">Email Notifications</p>
                  <p className="text-sm text-muted-foreground">Receive updates about your searches</p>
                </div>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input type="checkbox" className="sr-only peer" defaultChecked />
                  <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                </label>
              </div>

              <div className="flex items-center justify-between py-3 border-b border-border">
                <div>
                  <p className="font-medium text-foreground">Price Alerts</p>
                  <p className="text-sm text-muted-foreground">Get notified when prices drop</p>
                </div>
                <label className="relative inline-flex items-center cursor-pointer">
                  <input type="checkbox" className="sr-only peer" />
                  <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                </label>
              </div>

              <div className="flex items-center justify-between py-3">
                <div>
                  <p className="font-medium text-foreground">Language</p>
                  <p className="text-sm text-muted-foreground">Interface language</p>
                </div>
                <select className="px-3 py-2 bg-background border border-border rounded-md text-foreground">
                  <option value="en">English</option>
                  <option value="fr">Français</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      </ScrollArea>
    </div>
  )
}

