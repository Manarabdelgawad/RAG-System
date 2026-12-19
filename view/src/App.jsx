import { useState, useRef } from "react";
import {
  MessageSquare, Upload, RotateCcw, Sparkles, ArrowUp, CheckCircle,
} from "lucide-react";
import axios from "axios";

const API_URL = "http://localhost:8000";
const PROJECT_ID = "500"; // fixed project ID

export default function App() {
  const [activeTab, setActiveTab] = useState("chat");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const [file, setFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [pipelineStep, setPipelineStep] = useState(0);
  const fileInputRef = useRef(null);

  // --- UPLOAD PIPELINE ---
  const handleUpload = async () => {
    if (!file) return;
    setUploadStatus("Uploading file...");
    setPipelineStep(1);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const uploadRes = await axios.post(
        `${API_URL}/upload?project_id=${PROJECT_ID}`,
        formData,
        { headers: { "Content-Type": "multipart/form-data" } }
      );
      const { file_path, file_id } = uploadRes.data;

      setUploadStatus("Chunking document...");
      setPipelineStep(2);
      await axios.post(`${API_URL}/process`, {
        project_id: PROJECT_ID,
        file_path,
        file_id,
        filename: file.name,
        chunk_size: 200,
        overlap: 50,
        do_reset: 1,
      });

      setUploadStatus("Embedding chunks...");
      setPipelineStep(3);
      await axios.post(`${API_URL}/embed`, {
        project_id: PROJECT_ID,
        do_reset: 1,
      });

      setUploadStatus("✅ Document processed and embedded!");
      setPipelineStep(4);
    } catch (err) {
      console.error(err);
      setPipelineStep(0);
      setUploadStatus(
        "❌ Error: " + (err.response?.data?.error || err.message)
      );
    }
  };

  // --- ASK ---
  const handleAsk = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;

    const userMsg = { role: "user", text: question };
    setMessages((prev) => [...prev, userMsg]);
    setQuestion("");
    setLoading(true);

    try {
      const res = await axios.post(
        `${API_URL}/ask?project_id=${PROJECT_ID}`,
        { text: userMsg.text, limit: 5 }
      );

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: res.data.answer || "No answer returned.",
          // sources removed intentionally
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "❌ Error: " + (err.response?.data?.error || err.message),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const resetChat = () => {
    setMessages([]);
    setQuestion("");
  };

  return (
    <div className="flex h-screen w-screen bg-gradient-to-br from-[#0d0b14] via-[#1a122a] to-[#0d0b14] p-4 gap-4">
      {/* SIDEBAR */}
      <aside className="w-64 bg-[#110e19] border border-white/5 rounded-2xl flex flex-col justify-between p-4">
        <div>
          <div className="flex items-center gap-2 px-2 py-3 mb-4">
            <div className="w-8 h-8 rounded-full bg-purple-500/20 border border-purple-400 flex items-center justify-center">
              <Sparkles size={16} className="text-purple-400" />
            </div>
            <span className="font-bold text-lg tracking-wide">MyRAG</span>
          </div>

          <button
            onClick={resetChat}
            className="w-full bg-white/10 hover:bg-white/15 text-white rounded-xl py-2.5 px-4 flex items-center gap-2 text-sm mb-6 transition"
          >
            <MessageSquare size={16} /> New Chat
          </button>

          <p className="text-xs text-gray-500 px-2 mb-2">Features</p>
          <nav className="space-y-1 text-sm">
            <button
              onClick={() => setActiveTab("chat")}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition ${
                activeTab === "chat"
                  ? "bg-white/10 text-white"
                  : "text-gray-400 hover:bg-white/5"
              }`}
            >
              <MessageSquare size={16} /> Chat
            </button>
            <button
              onClick={() => setActiveTab("upload")}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition ${
                activeTab === "upload"
                  ? "bg-white/10 text-white"
                  : "text-gray-400 hover:bg-white/5"
              }`}
            >
              <Upload size={16} /> Upload Document
            </button>
          </nav>

          <div className="mt-6 px-2">
            <button
              onClick={() => {
                setFile(null);
                setUploadStatus("");
                setPipelineStep(0);
              }}
              className="w-full flex items-center gap-2 px-2 py-1.5 rounded-lg text-gray-400 hover:bg-white/5 text-xs"
            >
              <RotateCcw size={14} /> Clear Upload State
            </button>
          </div>
        </div>

        <div className="bg-[#181326] border border-white/10 rounded-xl p-4 text-center">
          <p className="text-sm font-semibold mb-1">RAG Pipeline</p>
          <p className="text-[11px] text-gray-400 mb-3">
            {pipelineStep === 4
              ? "Document embedded in Qdrant"
              : "Upload a document to begin"}
          </p>
          <div className="w-full h-1.5 bg-white/10 rounded-full overflow-hidden">
            <div
              className="h-full bg-purple-500 transition-all duration-500"
              style={{ width: `${(pipelineStep / 4) * 100}%` }}
            />
          </div>
        </div>
      </aside>

      {/* MAIN */}
      <main className="flex-1 bg-[#130f1d]/80 border border-white/5 rounded-2xl flex flex-col justify-between p-6 overflow-hidden">
        {/* Top bar minimal */}
        <div className="flex justify-between items-center">
          <div className="bg-white/5 border border-white/10 rounded-full px-4 py-1.5 text-xs text-gray-300">
            Groq LLM • Qdrant • MongoDB
          </div>
        </div>

        {/* UPLOAD VIEW */}
        {activeTab === "upload" && (
          <div className="flex-1 flex flex-col items-center justify-center text-center px-6">
            <div className="w-16 h-16 rounded-full bg-gradient-to-tr from-purple-700 via-purple-500 to-blue-400 shadow-[0_0_40px_rgba(155,92,255,0.6)] mb-4" />
            <h1 className="text-2xl font-medium mb-2">Upload RAG Document</h1>
            <p className="text-gray-400 text-sm mb-6">
              PDF, DOCX, or TXT — will be chunked, embedded, and indexed.
            </p>

            <input
              type="file"
              ref={fileInputRef}
              onChange={(e) => setFile(e.target.files[0])}
              className="hidden"
              accept=".pdf,.docx,.txt"
            />

            <div
              onClick={() => fileInputRef.current.click()}
              className="w-full max-w-md border-2 border-dashed border-white/15 hover:border-purple-500/60 rounded-2xl p-8 cursor-pointer transition bg-black/20"
            >
              <Upload className="mx-auto mb-2 text-purple-400" />
              <p className="text-sm text-gray-300">
                {file ? file.name : "Click to select a file"}
              </p>
              {file && (
                <p className="text-xs text-gray-500 mt-1">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              )}
            </div>

            <button
              onClick={handleUpload}
              disabled={!file || (pipelineStep > 0 && pipelineStep < 4)}
              className="mt-5 bg-purple-600 hover:bg-purple-500 disabled:opacity-40 px-6 py-2 rounded-xl text-sm font-medium flex items-center gap-2"
            >
              <CheckCircle size={16} />
              {pipelineStep > 0 && pipelineStep < 4
                ? "Processing..."
                : "Upload & Embed"}
            </button>

            {uploadStatus && (
              <p className="mt-4 text-sm text-purple-300">{uploadStatus}</p>
            )}
          </div>
        )}

        {/* CHAT VIEW */}
        {activeTab === "chat" && (
          <div className="flex-1 flex flex-col overflow-hidden my-4">
            {messages.length === 0 ? (
              <div className="flex-1 flex flex-col items-center justify-center">
                <div className="w-16 h-16 rounded-full bg-gradient-to-tr from-purple-700 via-purple-500 to-blue-400 shadow-[0_0_40px_rgba(155,92,255,0.6)] mb-4" />
                <h1 className="text-2xl font-medium">
                  Ready to Query Your Documents?
                </h1>
                <p className="text-xs text-gray-400 mt-2">
                  Upload a PDF, DOCX, or TXT then ask any question.
                </p>
              </div>
            ) : (
              <div className="flex-1 overflow-y-auto space-y-4 pr-2">
                {messages.map((m, idx) => (
                  <div
                    key={idx}
                    className={`p-4 rounded-xl max-w-2xl text-sm leading-relaxed ${
                      m.role === "user"
                        ? "bg-purple-600/20 border border-purple-500/30 ml-auto"
                        : "bg-white/5 border border-white/10"
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{m.text}</p>
                  </div>
                ))}
                {loading && (
                  <div className="text-xs text-purple-400 animate-pulse">
                    Generating answer...
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* INPUT BOX */}
        <div className="mt-auto">
          {activeTab === "chat" && (
            <form
              onSubmit={handleAsk}
              className="bg-[#181326] border border-white/10 rounded-2xl p-4 flex flex-col gap-3"
            >
              <div className="flex items-center gap-2">
                <Sparkles size={16} className="text-purple-400" />
                <input
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Ask anything about your document..."
                  className="w-full bg-transparent text-sm text-white focus:outline-none"
                />
              </div>

              <div className="flex justify-end items-center pt-2 border-t border-white/5">
                <button
                  type="submit"
                  disabled={loading}
                  className="w-8 h-8 rounded-full bg-purple-600 hover:bg-purple-500 flex items-center justify-center"
                >
                  <ArrowUp size={16} />
                </button>
              </div>
            </form>
          )}
        </div>
      </main>
    </div>
  );
}