/** @type {import('next').NextConfig} */
const nextConfig = {
  // Permite imagens de qualquer domínio (ajuste para produção)
  images: {
    remotePatterns: [
      { protocol: "http", hostname: "localhost" },
    ],
  },
};

module.exports = nextConfig;
