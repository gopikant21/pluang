/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    appDir: true,
  },
  typescript: {
    // Skip TypeScript errors during build (for demo purposes)
    ignoreBuildErrors: true,
  },
  eslint: {
    // Skip ESLint during build (for demo purposes)
    ignoreDuringBuilds: true,
  },
};

module.exports = nextConfig;
