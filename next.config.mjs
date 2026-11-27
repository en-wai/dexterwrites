import { readdirSync } from "node:fs";

const directory = new URL("./public/diary/", import.meta.url);
const staticPages = readdirSync(directory).filter((filename) => filename.endsWith(".html"));
const staticAssets = readdirSync(new URL("assets/", directory));
const routes = {
  "/": "index.html",
  "/blog": "writing.html",
  "/writing": "writing.html",
  "/work": "projects.html",
  "/projects": "projects.html",
  "/services": "contact.html",
  "/resume": "about.html",
  "/about": "about.html",
  "/contact": "contact.html",
};

/** @type {import("next").NextConfig} */
const nextConfig = {
  async rewrites() {
    return {
      beforeFiles: [
        ...Object.entries(routes).map(([source, file]) => ({ source, destination: "/diary/" + file })),
        ...staticPages.map((file) => ({ source: "/" + file, destination: "/diary/" + file })),
        ...staticAssets.map((file) => ({ source: "/assets/" + file, destination: "/diary/assets/" + file })),
      ],
    };
  },
};

export default nextConfig;
