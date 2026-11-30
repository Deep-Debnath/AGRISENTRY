import { useEffect, useRef, useState } from "react";
import api from "../services/api";

const languages = [
  { code: "en-IN", label: "English" },
  { code: "hi-IN", label: "हिन्दी" },
  { code: "bn-IN", label: "বাংলা" },
];

const suggestions = [
  "Why are there brown spots on my tomato leaves?",
  "Will this weather spread blight in my potato crop?",
  "How can I stop a leaf disease from spreading?",
];

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

// Reveals an answer a few characters at a time
function Typed({ text, onTick }) {
  const [count, setCount] = useState(0);

  useEffect(() => {
    if (count >= text.length) return;
    const timer = setTimeout(() => {
      setCount((c) => c + 3);
      onTick();
    }, 20);
    return () => clearTimeout(timer);
  }, [count, text, onTick]);

  return (
    <p className="whitespace-pre-wrap leading-7">{text.slice(0, count)}</p>
  );
}

export default function Ask() {
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [lang, setLang] = useState("en-IN");
  const [listening, setListening] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const recognitionRef = useRef(null);
  const bottomRef = useRef(null);

  const scrollDown = useRef(() =>
    bottomRef.current?.scrollIntoView({ block: "end" }),
  ).current;

  useEffect(() => () => recognitionRef.current?.abort(), []);
  useEffect(() => {
    if (messages.length) scrollDown();
  }, [messages, loading, scrollDown]);

  function toggleVoice() {
    if (listening) {
      recognitionRef.current?.stop();
      return;
    }
    if (!Recognition) {
      setError(
        "Voice input is not supported in this browser. Try Chrome or Edge.",
      );
      return;
    }
    setError("");
    const recognition = new Recognition();
    recognition.lang = lang;
    recognition.onresult = (e) => {
      const spoken = e.results[0][0].transcript;
      setText((old) => (old ? `${old} ${spoken}` : spoken));
    };
    recognition.onerror = (e) =>
      setError(`Voice input failed (${e.error}). You can type instead.`);
    recognition.onend = () => setListening(false);
    recognitionRef.current = recognition;
    recognition.start();
    setListening(true);
  }

  async function send(value) {
    const question = value.trim();
    if (!question || loading) return;

    recognitionRef.current?.abort();
    const history = messages.slice(-6);
    setMessages((m) => [...m, { role: "farmer", text: question }]);
    setText("");
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/api/ask", { question });

      setMessages((m) => [...m, { role: "assistant", text: res.data.answer }]);
      if (!res.ok) throw new Error();
      const data = await res.json();
      setMessages((m) => [...m, { role: "assistant", text: data.answer }]);
    } catch {
      setError("Could not get an answer. Check that the backend is running.");
      setMessages((m) => m.slice(0, -1));
      setText(question);
    } finally {
      setLoading(false);
    }
  }

  const empty = messages.length === 0;

  return (
    <div className="mx-auto flex min-h-[calc(100dvh-8rem)] max-w-3xl flex-col md:min-h-[calc(100dvh-4rem)]">
      {!empty && (
        <button
          onClick={() => {
            setMessages([]);
            setError("");
          }}
          disabled={loading}
          className="self-end rounded-full border border-gray-300 bg-white px-4 py-2 text-sm disabled:opacity-40"
        >
          + New chat
        </button>
      )}

      <div className="flex flex-1 flex-col py-4" aria-live="polite">
        {empty ? (
          <div className="flex flex-1 flex-col justify-center gap-8">
            <div className="text-center">
              <p className="text-4xl text-brand" aria-hidden="true">
                ❧
              </p>
              <h1 className="mt-3 text-3xl font-semibold md:text-4xl">
                Namaste, what is troubling your crop?
              </h1>
            </div>
            <div className="space-y-2">
              {suggestions.map((s) => (
                <button
                  key={s}
                  onClick={() => send(s)}
                  disabled={loading}
                  className="block w-full rounded-2xl bg-white p-4 text-left hover:bg-green-50"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {messages.map((m, i) =>
              m.role === "farmer" ? (
                <p
                  key={i}
                  className="ml-auto w-fit max-w-[85%] whitespace-pre-wrap rounded-3xl bg-brand px-5 py-3 text-white"
                >
                  {m.text}
                </p>
              ) : (
                <div key={i}>
                  <p className="mb-1 text-sm font-bold text-brand">
                    AgriSentry
                  </p>
                  <Typed text={m.text} onTick={scrollDown} />
                </div>
              ),
            )}
            {loading && (
              <p className="animate-pulse text-gray-500">Thinking...</p>
            )}
          </div>
        )}
        <div ref={bottomRef} className="scroll-mb-48" />
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send(text);
        }}
        className="sticky bottom-20 rounded-3xl border border-gray-200 bg-white p-3 shadow-lg md:bottom-4"
      >
        {error && <p className="px-2 pb-2 text-sm text-red-700">{error}</p>}

        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={2}
          maxLength={1000}
          onKeyDown={(e) => {
            if (
              e.key === "Enter" &&
              !e.shiftKey &&
              !e.nativeEvent.isComposing
            ) {
              e.preventDefault();
              send(text);
            }
          }}
          aria-label="Your question"
          placeholder={listening ? "Listening..." : "Ask AgriSentry"}
          className="w-full resize-none bg-transparent px-2 outline-none"
        />

        <div className="flex items-center justify-end gap-2">
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value)}
            aria-label="Voice language"
            className="mr-auto rounded-full bg-cream px-3 py-2 text-sm"
          >
            {languages.map((l) => (
              <option key={l.code} value={l.code}>
                {l.label}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={toggleVoice}
            aria-label={listening ? "Stop listening" : "Speak your question"}
            className={`flex h-11 w-11 items-center justify-center rounded-full ${
              listening
                ? "animate-pulse bg-red-100 text-red-700"
                : "bg-cream text-brand"
            }`}
          >
            <svg
              viewBox="0 0 24 24"
              className="h-5 w-5"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              aria-hidden="true"
            >
              <rect x="9" y="3" width="6" height="11" rx="3" />
              <path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
            </svg>
          </button>

          <button
            type="submit"
            disabled={!text.trim() || loading}
            aria-label="Send"
            className="flex h-11 w-11 items-center justify-center rounded-full bg-brand text-xl text-white disabled:opacity-40"
          >
            ↑
          </button>
        </div>
      </form>
    </div>
  );
}
