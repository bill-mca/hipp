import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App";

// No StrictMode: its double-invoked effects would trigger duplicate full-res
// frame cleans on the backend during development.
createRoot(document.getElementById("root")!).render(<App />);
