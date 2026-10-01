import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Fully static site: every page is prerendered from research-data at build time.
  output: "export",
  images: { unoptimized: true },
  poweredByHeader: false,
  reactStrictMode: true,
};

export default nextConfig;
