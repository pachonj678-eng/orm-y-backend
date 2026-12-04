import { defineConfig } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";

export default defineConfig({
  base: process.env.GITHUB_ACTIONS === "true" ? "/orm-y-backend/" : "/",
  plugins: [svelte()],
});
