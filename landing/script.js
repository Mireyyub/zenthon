const FEATURES = [
  { title: "Config + data/leon/ persist", desc: "Konfiqurasiya və davamlı yaddaş saxlanması", status: "ok", label: "İşləyir" },
  { title: "FactStore / Graph / Learning / Vector", desc: "Bilik qeydiyyat sistemi (registry)", status: "ok", label: "İşləyir" },
  { title: "Curriculum volumes + eval", desc: "Tədris modulları və qiymətləndirmə", status: "ok", label: "İşləyir" },
  { title: "ReasoningEngine", desc: "Evidence, conflict → UNKNOWN, trace — tək yol", status: "ok", label: "İşləyir" },
  { title: "Memory retrieve + promotion", desc: "Yaddaşdan çağırış + valideənmiş təbliğ", status: "ok", label: "İşləyir" },
  { title: "Production agents: react, coding", desc: "Agent idarəetməsi (manager)", status: "ok", label: "İşləyir" },
  { title: "LLMProvider", desc: "Ollama / Mock — lokal LLM dəstəyi", status: "ok", label: "İşləyir" },
  { title: "FastAPI /api/v1 + WebSocket /ws", desc: "Lokal gateway, standart 127.0.0.1", status: "ok", label: "İşləyir" },
  { title: "Security allowlist + PathSandbox", desc: "Audit jurnalı ilə təhlükəsizlik qapısı", status: "ok", label: "İşləyir" },
  { title: "SelfView / SelfImprove / SelfMutate", desc: "Mutasiya qapalı rejimdə (LEON_ALLOW_MUTATE)", status: "ok", label: "İşləyir" },
  { title: "SQLite durable tasks", desc: "Facts/graph hələ JSON-primary", status: "soft", label: "Qismən" },
  { title: "React UI client (ui/)", desc: "Chat + status — minimal, brauzerdə AI yoxdur", status: "soft", label: "Minimal" },
  { title: "Tauri shell", desc: "Yalnız seed səviyyəsində", status: "soft", label: "Seed" },
  { title: "Full document RAG (PDF → rerank)", desc: "Hələ mövcud deyil", status: "bad", label: "Yoxdur" },
  { title: "Full multimodal / AGI", desc: "Hələ mövcud deyil", status: "bad", label: "Yoxdur" },
];

const grid = document.getElementById("features-grid");

FEATURES.forEach((f) => {
  const card = document.createElement("article");
  card.className = "card";

  const status = document.createElement("span");
  status.className = `status ${f.status}`;
  status.textContent = f.label;

  const title = document.createElement("h3");
  title.textContent = f.title;

  const desc = document.createElement("p");
  desc.textContent = f.desc;

  card.append(status, title, desc);
  grid.appendChild(card);
});

document.getElementById("year").textContent = new Date().getFullYear();
