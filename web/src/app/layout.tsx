import type { Metadata, Viewport } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";

import SiteFooter from "@/components/SiteFooter";
import SiteHeader from "@/components/SiteHeader";
import { getLabResults } from "@/lib/data";

import "./globals.css";

const inter = Inter({ variable: "--font-inter", subsets: ["latin"], display: "swap" });
const jetbrains = JetBrains_Mono({ variable: "--font-jetbrains", subsets: ["latin"], display: "swap" });

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL;
const DESCRIPTION =
  "Five well-known trading strategies, tested on 15 ETFs over almost two decades with realistic costs and fixed " +
  "pass/fail rules. See which ones survive.";

export const metadata: Metadata = {
  metadataBase: SITE_URL ? new URL(SITE_URL) : undefined,
  title: {
    default: "Systematic Alpha Lab — Do simple trading rules survive reality?",
    template: "%s · Systematic Alpha Lab",
  },
  description: DESCRIPTION,
  openGraph: {
    title: "Systematic Alpha Lab",
    description: DESCRIPTION,
    type: "website",
  },
};

export const viewport: Viewport = {
  themeColor: "#070b14",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  const { meta } = getLabResults();
  return (
    <html lang="en" className={`${inter.variable} ${jetbrains.variable}`}>
      <body className="flex min-h-dvh flex-col font-sans antialiased">
        <a
          href="#main"
          className="sr-only z-50 rounded-lg bg-accent px-3 py-2 font-medium text-canvas focus:not-sr-only focus:fixed focus:left-4 focus:top-3"
        >
          Skip to content
        </a>
        <SiteHeader />
        <main id="main" className="mx-auto w-full max-w-6xl flex-1 overflow-x-clip px-4 pt-8 sm:px-6 sm:pt-12">
          {children}
        </main>
        <SiteFooter dataEnd={meta.data_end} />
      </body>
    </html>
  );
}
