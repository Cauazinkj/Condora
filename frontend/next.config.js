/** @type {import('next').NextConfig} */
const legacyRedirects = require("./legacy-redirects.json");

const internalApi =
  process.env.INTERNAL_API_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

const nextConfig = {
  images: {
    remotePatterns: [{ protocol: "http", hostname: "localhost" }],
  },
  async redirects() {
    return legacyRedirects;
  },
  // Proxy /api → backend: cookies ficam em localhost:3000 (mesma origem do browser)
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${internalApi}/api/:path*`,
      },
    ];
  },
};

module.exports = nextConfig;
