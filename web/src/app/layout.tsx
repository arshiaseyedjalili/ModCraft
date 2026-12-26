import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ModCraft v2.0 Studio — Universal Multi-Version Minecraft Mod Engine",
  description:
    "Architect, scaffold, port, and audit Minecraft mods across ANY version (1.12.2–1.21.5+) and loader (Fabric, NeoForge, Forge, Quilt). Engineered by Arshia Seyedjalili (ArshiaAi).",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen antialiased selection:bg-emerald-500/30 selection:text-emerald-200">
        {children}
      </body>
    </html>
  );
}
