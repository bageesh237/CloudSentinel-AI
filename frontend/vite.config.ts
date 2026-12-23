import path from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, type UserConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { visualEdits } from "@emergentbase/visual-edits/vite";

// Supervisor exports DISABLE_HOT_RELOAD=true when the platform sets ENABLE_RELOAD=false.
const hotReloadDisabled = process.env.DISABLE_HOT_RELOAD === "true";
const visualEditsDisabled = process.env.DISABLE_VISUAL_EDITS === "true";
const overlayDisabled = process.env.DISABLE_EMERGENT_OVERLAY === "true";
const projectRoot = fileURLToPath(new URL(".", import.meta.url));

async function loadEmergentOverlay() {
  if (overlayDisabled) return null;
  try {
    const overlay = await import("@emergentbase/overlay/vite");
    return overlay.emergentOverlay?.();
  } catch {
    return null;
  }
}

if (!hotReloadDisabled) process.env.CHOKIDAR_USEPOLLING = "true";

export default defineConfig(async () => {
  const overlay = await loadEmergentOverlay();
  const config = {
    plugins: [
      react(),
      tailwindcss(),
      ...(!visualEditsDisabled ? [visualEdits()] : []),
      ...(overlay ? [overlay] : []),
    ],
    resolve: {
      alias: {
        "@": path.resolve(projectRoot, "./src"),
        "lucide-react": path.resolve(projectRoot, "./src/lib/lucide-react.tsx"),
        "lucide-react-upstream": path.resolve(projectRoot, "./node_modules/lucide-react"),
        "recharts": path.resolve(projectRoot, "./src/lib/recharts.tsx"),
        "recharts-upstream": path.resolve(projectRoot, "./node_modules/recharts"),
      },
    },
    optimizeDeps: {
      include: [
        "@base-ui/react/button", "@base-ui/react/checkbox", "@base-ui/react/dialog",
        "@base-ui/react/input", "@base-ui/react/menu", "@base-ui/react/merge-props",
        "@base-ui/react/popover", "@base-ui/react/select", "@base-ui/react/tabs",
        "@base-ui/react/use-render", "@tanstack/react-query", "class-variance-authority",
        "clsx", "date-fns", "@icons-pack/react-simple-icons", "lucide-react-upstream",
        "motion/react", "next-themes", "react", "react-day-picker", "react-dom/client",
        "react-is", "react-router-dom", "recharts-upstream", "sonner", "tailwind-merge",
      ],
    },
    server: {
      host: true,
      port: 3000,
      allowedHosts: true,
      cors: true,
      hmr: hotReloadDisabled ? false : undefined,
      watch: { usePolling: true, interval: 300 },
      proxy: { "/api": "http://localhost:8001" },
    },
  } satisfies UserConfig;
  return config;
});