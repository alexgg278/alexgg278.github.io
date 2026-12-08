import { PROJECTS } from "@/lib/data";

/** Conceptual architecture diagrams, never client screenshots. */
const FLOWS: Record<string, string[]> = {
  "chatgpt-app": ["User question", "MCP tools", "RAG retrieval", "Interactive answer"],
  "digital-twins": ["Data contracts", "ETL & Athena", "Profile agents", "Customer profiles"],
  "analytics-agent": ["Business question", "Semantic catalog", "SQL & Athena", "Metrics & charts"],
  "document-ai": ["Email & PDF", "Multimodal extraction", "Field validation", "Human review"],
  "voice-agent": ["Incoming call", "Intent routing", "Specialist agent", "Genesys handoff"],
  "rfp-agents": ["RFP requirements", "Agentic retrieval", "Draft & judge loop", "Validated proposal"],
  "compliance-rag": ["Sales question", "Hybrid search", "Grounded answer", "Quality evaluation"],
};

export default function MiniUI({ id }: { id: string }) {
  const project = PROJECTS.find((p) => p.id === id);
  return (
    <div className="mu">
      <style>{`
        .mu{width:100%;height:100%;padding:22px;border-radius:18px;background:var(--paper);overflow:hidden}
        .mu-title{font:500 11px/1.5 var(--font-mono);text-transform:uppercase;color:var(--mute);margin:0 0 20px}
        .mu-step{padding:14px 18px;border-radius:12px;background:var(--card);box-shadow:var(--hair);font-size:14px}
        .mu-arrow{text-align:center;height:25px;line-height:25px;color:var(--mute)}
        .mu-step:last-child{background:var(--ink);color:var(--paper)}
      `}</style>
      <p className="mu-title">{project?.title} / Architecture</p>
      <div>
        {(FLOWS[id] ?? []).map((step, i) => (
          <div key={step}>
            {i > 0 && <div className="mu-arrow">↓</div>}
            <div className="mu-step">{String(i + 1).padStart(2, "0")} · {step}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
