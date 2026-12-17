"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

type Citation = { doc_id: string; page: number; snippet: string; ref: number };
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

function openCitation(id: string) {
  const el = document.getElementById(id) as HTMLDetailsElement | null;
  if (el) {
    el.open = true;
    el.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

/** Render **bold** markers as real bold text instead of showing the asterisks. */
function renderBold(text: string, keyPrefix: number) {
  return text.split(/(\*\*[^*]+\*\*)/g).map((piece, j) =>
    piece.startsWith("**") && piece.endsWith("**") ? (
      <strong key={`${keyPrefix}-${j}`}>{piece.slice(2, -2)}</strong>
    ) : (
      <span key={`${keyPrefix}-${j}`}>{piece}</span>
    )
  );
}

/** Answer text with [S3]-style tags turned into clickable superscript numbers. */
function AnswerText({ text, citations, msgId }: { text: string; citations: Citation[]; msgId: number }) {
  const parts = text.split(/(\[S?\d+\])/g);
  return (
    <p className="whitespace-pre-wrap leading-relaxed">
      {parts.map((part, i) => {
        const match = part.match(/^\[S?(\d+)\]$/);
        if (!match) return <span key={i}>{renderBold(part, i)}</span>;
        const position = citations.findIndex((c) => c.ref === Number(match[1]));
        if (position === -1) return null; // a tag with no matching source: hide it
        return (
          <button
            key={i}
            onClick={() => openCitation(`cite-${msgId}-${position}`)}
            className="mx-0.5 align-super text-xs font-semibold text-blue-600 hover:underline"
            title="Show source"
          >
            {position + 1}
          </button>
        );
      })}
    </p>
  );
}

export default function Home() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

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

  // Keep the newest message in view
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  function toggle(docId: string) {
    setSelected((prev) =>
      prev.includes(docId) ? prev.filter((d) => d !== docId) : [...prev, docId]
    );
  }

  function newChat() {
    setMessages([]);
    setError(null);
    setQuestion("");
  }

  async function ask(e: FormEvent) {
    e.preventDefault();
    const q = question.trim();
    if (q.length < 3 || loading || selected.length === 0) return;

    setMessages((prev) => [...prev, { role: "user", text: q }]);
    setQuestion("");
    setLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q, doc_ids: selected }),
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

  const canAsk = !loading && question.trim().length >= 3 && selected.length > 0;

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col px-4 py-6 text-slate-900 sm:py-10">
      <header className="mb-6 flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold sm:text-3xl">FinSight</h1>
          <p className="text-sm text-slate-500 sm:text-base">
            Ask questions about company annual reports. Every answer cites its page.
          </p>
        </div>
        {messages.length > 0 && (
          <button
            onClick={newChat}
            className="shrink-0 rounded-lg border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50"
          >
            New chat
          </button>
        )}
      </header>

      {/* Report picker */}
      <section className="mb-2 flex flex-wrap gap-2">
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
      {documents.length > 0 && selected.length === 0 && (
        <p className="mb-2 text-sm text-amber-700">Select at least one report to search.</p>
      )}

      {/* Conversation */}
      <section className="mt-4 flex-1 space-y-4">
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
            <div key={i} className="ml-auto max-w-[85%] rounded-2xl bg-blue-600 px-4 py-2 text-white">
              {m.text}
            </div>
          ) : (
            <div key={i} className="max-w-[95%] rounded-2xl border border-slate-200 px-4 py-3">
              <AnswerText text={m.text} citations={m.citations} msgId={i} />

              {m.tools.length > 0 && (
                <div className="mt-2 flex flex-wrap gap-2 text-xs text-slate-500">
                  {m.tools.includes("search_reports") && (
                    <span className="rounded bg-slate-100 px-2 py-0.5">🔍 searched the reports</span>
                  )}
                  {m.tools.includes("calculate_ratio") && (
                    <span className="rounded bg-slate-100 px-2 py-0.5">🧮 calculated exactly</span>
                  )}
                </div>
              )}

              {m.citations.length > 0 && (
                <div className="mt-3 space-y-1 border-t border-slate-100 pt-2">
                  <p className="text-xs font-medium text-slate-500">Sources</p>
                  {m.citations.map((c, j) => (
                    <details key={j} id={`cite-${i}-${j}`} className="text-sm">
                      <summary className="cursor-pointer text-blue-700">
                        {j + 1}. {LABELS[c.doc_id] ?? c.doc_id} · page {c.page}
                      </summary>
                      <p className="mt-1 whitespace-pre-wrap rounded bg-slate-50 p-2 text-xs text-slate-600">
                        {c.snippet}…
                      </p>
                    </details>
                  ))}
                </div>
              )}
            </div>
          )
        )}

        {loading && (
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <span className="inline-block h-2 w-2 animate-pulse rounded-full bg-blue-600" />
            Searching the reports and checking the numbers…
          </div>
        )}
        <div ref={bottomRef} />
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
          disabled={loading}
          placeholder="Ask about revenue, profit, assets, ratios…"
          className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-600 disabled:bg-slate-50"
        />
        <button
          type="submit"
          disabled={!canAsk}
          className="rounded-lg bg-blue-600 px-4 py-2 font-medium text-white disabled:opacity-40"
        >
          {loading ? "…" : "Ask"}
        </button>
      </form>

      <footer className="mt-2 text-center text-xs text-slate-400">
        Answers come only from the selected annual reports and may contain errors. Not investment advice.
      </footer>
    </main>
  );
}