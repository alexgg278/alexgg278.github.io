import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Static site written to out/, as required by GitHub Pages.
  output: "export",
  reactStrictMode: true,
  poweredByHeader: false,
  images: { unoptimized: true },
};

export default nextConfig;
