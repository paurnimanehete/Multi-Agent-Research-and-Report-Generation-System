"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Copy, Check, Eye, EyeOff, Settings2, Zap } from "lucide-react";
import { Sidebar } from "@/components/dashboard/sidebar";
import { Navbar } from "@/components/dashboard/navbar";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { mockSettings } from "@/lib/mock-data";

export default function SettingsPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [showApiKey, setShowApiKey] = useState(false);
  const [copied, setCopied] = useState(false);
  const [settings, setSettings] = useState(mockSettings);

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.1, delayChildren: 0.2 },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.3 } },
  };

  const handleCopyApiKey = () => {
    navigator.clipboard.writeText("sk_live_your_api_key_here");
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const toggleSetting = (key: keyof typeof settings) => {
    setSettings((prev) => ({
      ...prev,
      [key]: !prev[key],
    }));
  };

  return (
    <div className="flex h-screen bg-background overflow-hidden">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex-1 flex flex-col overflow-hidden">
        <Navbar onMenuClick={() => setSidebarOpen(true)} />

        <main className="flex-1 overflow-auto">
          <div className="p-4 md:p-8 max-w-4xl mx-auto">
            {/* Header */}
            <motion.div
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              className="mb-8"
            >
              <h1 className="text-3xl md:text-4xl font-bold mb-2 gradient-text">
                Settings
              </h1>
              <p className="text-muted-foreground">
                Configure your ResearchAI platform settings
              </p>
            </motion.div>

            {/* Settings Sections */}
            <motion.div
              variants={containerVariants}
              initial="hidden"
              animate="visible"
              className="space-y-6"
            >
              {/* API Configuration */}
              <motion.div
                variants={itemVariants}
                className="p-6 glass rounded-xl border border-white/10"
              >
                <h2 className="text-xl font-semibold mb-6 text-foreground flex items-center gap-2">
                  <Zap size={20} className="text-accent" />
                  API Configuration
                </h2>

                <div className="space-y-4">
                  <div>
                    <label className="text-sm font-medium text-foreground mb-2 block">
                      API Key
                    </label>
                    <div className="flex gap-2">
                      <div className="flex-1 relative">
                        <Input
                          type={showApiKey ? "text" : "password"}
                          value={settings.apiKey}
                          readOnly
                          className="bg-white/5 border-white/10 text-foreground placeholder:text-muted-foreground pr-10"
                        />
                        <button
                          onClick={() => setShowApiKey(!showApiKey)}
                          className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition"
                        >
                          {showApiKey ? (
                            <EyeOff size={18} />
                          ) : (
                            <Eye size={18} />
                          )}
                        </button>
                      </div>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={handleCopyApiKey}
                        className="gap-2"
                      >
                        {copied ? (
                          <>
                            <Check size={16} />
                            <span className="hidden sm:inline">Copied</span>
                          </>
                        ) : (
                          <>
                            <Copy size={16} />
                            <span className="hidden sm:inline">Copy</span>
                          </>
                        )}
                      </Button>
                    </div>
                    <p className="text-xs text-muted-foreground mt-2">
                      Keep this key secure and never share it publicly
                    </p>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm font-medium text-foreground mb-2 block">
                        Timeout (ms)
                      </label>
                      <Input
                        type="number"
                        value={settings.timeout}
                        className="bg-white/5 border-white/10 text-foreground"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-foreground mb-2 block">
                        Max Retries
                      </label>
                      <Input
                        type="number"
                        value={settings.maxRetries}
                        className="bg-white/5 border-white/10 text-foreground"
                      />
                    </div>
                  </div>
                </div>
              </motion.div>

              {/* Feature Toggles */}
              <motion.div
                variants={itemVariants}
                className="p-6 glass rounded-xl border border-white/10"
              >
                <h2 className="text-xl font-semibold mb-6 text-foreground flex items-center gap-2">
                  <Settings2 size={20} className="text-accent" />
                  Features & Preferences
                </h2>

                <div className="space-y-4">
                  {/* Auto Retry */}
                  <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg border border-white/10">
                    <div>
                      <p className="font-medium text-foreground">Auto Retry</p>
                      <p className="text-sm text-muted-foreground">
                        Automatically retry failed tasks
                      </p>
                    </div>
                    <button
                      onClick={() => toggleSetting("autoRetry")}
                      className={`relative w-12 h-6 rounded-full transition ${
                        settings.autoRetry
                          ? "bg-gradient-to-r from-primary to-accent"
                          : "bg-white/10"
                      }`}
                    >
                      <div
                        className={`absolute top-1 w-5 h-5 bg-white rounded-full transition-transform ${
                          settings.autoRetry ? "translate-x-6" : "translate-x-1"
                        }`}
                      />
                    </button>
                  </div>

                  {/* Notifications */}
                  <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg border border-white/10">
                    <div>
                      <p className="font-medium text-foreground">
                        Notifications
                      </p>
                      <p className="text-sm text-muted-foreground">
                        Receive alerts for important events
                      </p>
                    </div>
                    <button
                      onClick={() =>
                        toggleSetting("enableNotifications")
                      }
                      className={`relative w-12 h-6 rounded-full transition ${
                        settings.enableNotifications
                          ? "bg-gradient-to-r from-primary to-accent"
                          : "bg-white/10"
                      }`}
                    >
                      <div
                        className={`absolute top-1 w-5 h-5 bg-white rounded-full transition-transform ${
                          settings.enableNotifications
                            ? "translate-x-6"
                            : "translate-x-1"
                        }`}
                      />
                    </button>
                  </div>

                  {/* Theme */}
                  <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg border border-white/10">
                    <div>
                      <p className="font-medium text-foreground">Theme</p>
                      <p className="text-sm text-muted-foreground">
                        Current: {settings.theme}
                      </p>
                    </div>
                    <Badge className="bg-gradient-to-r from-primary to-accent border-0">
                      {settings.theme}
                    </Badge>
                  </div>

                  {/* Language */}
                  <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg border border-white/10">
                    <div>
                      <p className="font-medium text-foreground">Language</p>
                      <p className="text-sm text-muted-foreground">
                        Current: English
                      </p>
                    </div>
                    <Badge variant="outline" className="text-xs">
                      {settings.language.toUpperCase()}
                    </Badge>
                  </div>
                </div>
              </motion.div>

              {/* Danger Zone */}
              <motion.div
                variants={itemVariants}
                className="p-6 glass rounded-xl border border-red-500/20 bg-red-500/5"
              >
                <h2 className="text-xl font-semibold mb-6 text-red-400">
                  Danger Zone
                </h2>

                <div className="space-y-3">
                  <Button
                    variant="outline"
                    className="w-full justify-center border-red-500/30 text-red-400 hover:bg-red-500/10"
                  >
                    Reset All Settings
                  </Button>
                  <Button
                    variant="outline"
                    className="w-full justify-center border-red-500/30 text-red-400 hover:bg-red-500/10"
                  >
                    Clear Cache
                  </Button>
                </div>
              </motion.div>

              {/* Save Button */}
              <motion.div variants={itemVariants} className="flex gap-4">
                <Button className="flex-1 bg-gradient-to-r from-primary to-accent hover:opacity-90 gap-2">
                  <Check size={18} />
                  Save Changes
                </Button>
                <Button variant="outline" className="flex-1">
                  Cancel
                </Button>
              </motion.div>
            </motion.div>
          </div>
        </main>
      </div>
    </div>
  );
}
