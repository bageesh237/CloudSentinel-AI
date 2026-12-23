import { Routes, Route } from "react-router-dom";
import AppShell from "@/components/AppShell";
import Overview from "@/pages/Overview";
import Incidents from "@/pages/Incidents";
import Security from "@/pages/Security";
import Infrastructure from "@/pages/Infrastructure";
import AiAssistant from "@/pages/AiAssistant";
import Settings from "@/pages/Settings";

// One <Route> per page in src/pages; BrowserRouter already wraps this in main.tsx.
export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route path="/" element={<Overview />} />
        <Route path="/incidents" element={<Incidents />} />
        <Route path="/security" element={<Security />} />
        <Route path="/infrastructure" element={<Infrastructure />} />
        <Route path="/ai-assistant" element={<AiAssistant />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
    </Routes>
  );
}