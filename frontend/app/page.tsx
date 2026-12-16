"use client";

import { useEffect, useState, type FormEvent } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

type Citation = { doc_id: string; page: number; snippet: string };
type AskResponse = { answer: string; citations: Citation[]; tools_used: string[] };
type DocumentInfo = { doc_id: string; chunks: number };
type Message =
  | { role: "user"; text: string }
  | { role: "assistant"; text: string; citations: Citation[]; tools: string[] };

const LABELS: Record<string, string> = {
  infosys_fy25: "Infosys FY25",
  infosys_fy24: "Infosys FY24",
  hdfcbank_fy25: "HDFC Bank FY25",
  hdfcbank_fy24: "HDFC Bank FY24",
};

const EXAMPLES = [
  "What was Infosys's consolidated profit for the year in FY25?",
  "By what percentage did Infosys's consolidated revenue grow from FY24 to FY25?",
  "What was HDFC Bank's consolidated net profit in FY25?",
];

export default function Home() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // On first load: ask the API which reports are ready
  useEffect(() => {
    fetch(`${API_URL}/documents`)
      .then((res) => res.json())
      .then((docs: DocumentInfo[]) => {
        const ready = docs.filter((d) => d.chunks > 0);
        setDocuments(ready);
        setSelected(ready.map((d) => d.doc_id));
      })
      .catch(() => setError("Can't reach the FinSight API. Is the backend running?"));
  }, []);

  function toggle(docId: string) {
    setSelected((prev) =>
      prev.includes(docId) ? prev.filter((d) => d !== docId) : [...prev, docId]
    );
  }

  async function ask(e: FormEvent) {
    e.preventDefault();
    const q = question.trim();
    if (q.length < 3 || loading) return;

    setMessages((prev) => [...prev, { role: "user", text: q }]);
    setQuestion("");
    setLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q, doc_ids: selected.length ? selected : null }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(
          typeof body.detail === "string" ? body.detail : `Request failed (${res.status})`
        );
      }
      const data: AskResponse = await res.json();
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.answer, citations: data.citations, tools: data.tools_used },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col bg-white px-4 py-8 text-slate-900">
      <header className="mb-6">
        <h1 className="text-3xl font-bold">FinSight</h1>
        <p className="text-slate-500">
          Ask questions about company annual reports. Every answer cites its page.
        </p>
      </header>

      {/* Report picker */}
      <section className="mb-6 flex flex-wrap gap-2">
        {documents.map((d) => (
          <label
            key={d.doc_id}
            className={`cursor-pointer rounded-full border px-3 py-1 text-sm ${
              selected.includes(d.doc_id)
                ? "border-blue-600 bg-blue-50 text-blue-700"
                : "border-slate-300 text-slate-500"
            }`}
          >
            <input
              type="checkbox"
              className="mr-2"
              checked={selected.includes(d.doc_id)}
              onChange={() => toggle(d.doc_id)}
            />
            {LABELS[d.doc_id] ?? d.doc_id}
          </label>
        ))}
      </section>

      {/* Conversation */}
      <section className="flex-1 space-y-4">
        {messages.length === 0 && (
          <div className="space-y-2">
            <p className="text-sm text-slate-500">Try one of these:</p>
            {EXAMPLES.map((ex) => (
              <button
                key={ex}
                onClick={() => setQuestion(ex)}
                className="block w-full rounded-lg border border-slate-200 px-3 py-2 text-left text-sm hover:bg-slate-50"
              >
                {ex}
              </button>
            ))}
          </div>
        )}

        {messages.map((m, i) =>
          m.role === "user" ? (
            <div key={i} className="ml-auto max-w-[80%] rounded-2xl bg-blue-600 px-4 py-2 text-white">
              {m.text}
            </div>
          ) : (
            <div key={i} className="max-w-[90%] rounded-2xl border border-slate-200 px-4 py-3">
              <p className="whitespace-pre-wrap">{m.text}</p>

              {m.tools.length > 0 && (
                <p className="mt-2 text-xs text-slate-500">
                  {m.tools.includes("search_reports") && "🔍 searched the reports  "}
                  {m.tools.includes("calculate_ratio") && "🧮 calculated exactly"}
                </p>
              )}

              {m.citations.length > 0 && (
                <div className="mt-3 space-y-1 border-t border-slate-100 pt-2">
                  {m.citations.map((c, j) => (
                    <details key={j} className="text-sm">
                      <summary className="cursor-pointer text-blue-700">
                        {LABELS[c.doc_id] ?? c.doc_id} · page {c.page}
                      </summary>
                      <p className="mt-1 whitespace-pre-wrap text-xs text-slate-600">{c.snippet}…</p>
                    </details>
                  ))}
                </div>
              )}
            </div>
          )
        )}

        {loading && (
          <div className="text-sm text-slate-500">Thinking… searching the reports</div>
        )}
      </section>

      {error && (
        <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Question box */}
      <form onSubmit={ask} className="sticky bottom-0 mt-6 flex gap-2 bg-white py-3">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about revenue, profit, assets, ratios…"
          className="flex-1 rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-600"
        />
        <button
          type="submit"
          disabled={loading || question.trim().length < 3}
          className="rounded-lg bg-blue-600 px-4 py-2 font-medium text-white disabled:opacity-40"
        >
          Ask
        </button>
      </form>
    </main>
  );
}