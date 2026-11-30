import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router";
import api from "../services/api";
import ScanHistory from "../components/ScanHistory";

const ROVER_PHOTO_URL = "/rover-photo.jpg";

export default function Scan() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [crop, setCrop] = useState("tomato");
  const [location, setLocation] = useState("Kolkata, West Bengal");
  const [language, setLanguage] = useState("bengali");
  const [question, setQuestion] = useState(
    "Please examine this crop and identify possible diseases.",
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const lastPhoto = useRef("");
  const navigate = useNavigate();

  useEffect(() => {
    async function loadPhoto() {
      try {
        const res = await fetch(ROVER_PHOTO_URL, { cache: "no-store" });
        if (!res.ok) return;

        const blob = await res.blob();
        if (!blob.type.startsWith("image/")) return;

        const id = `${blob.size}-${res.headers.get("last-modified")}`;
        if (id === lastPhoto.current) return;

        lastPhoto.current = id;
        setFile(new File([blob], "rover-photo.jpg", { type: blob.type }));
        setPreview(URL.createObjectURL(blob));
        setError("");
      } catch {
        // No rover photo available yet.
      }
    }

    loadPhoto();
    const timer = setInterval(loadPhoto, 5000);
    return () => clearInterval(timer);
  }, []);

  function selectImage(event) {
    const selected = event.target.files?.[0];
    if (!selected) return;

    if (!selected.type.startsWith("image/")) {
      setError("Please select an image.");
      return;
    }

    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setError("");
  }

  async function analyse() {
    if (!file || loading) return;

    setLoading(true);
    setError("");

    try {
      // 1. Upload and save the scan.
      const form = new FormData();
      form.append("image", file);
      form.append("crop", crop);
      form.append("location", location);

      const uploadResponse = await api.post("/api/scan", form);
      const scanId = uploadResponse.data.scan_id;

      if (!scanId) {
        throw new Error("Backend did not return a scan ID.");
      }

      // 2. Ask Gemini + RAG to diagnose the saved image.
      const diagnosisResponse = await api.post(
        `/api/scans/${scanId}/diagnose`,
        {
          question,
          language: language,
        },
      );

      // 3. Open the report.
      navigate("/report", {
        state: {
          result: {
            ...diagnosisResponse.data,
            weather: uploadResponse.data.weather,
            diagnosis: diagnosisResponse.data.diagnosis,
          },
          crop,
          location,
          preview,
          scanId,
        },
      });
    } catch (err) {
      console.error("Scan failed:", err.response?.data || err);
      setError(
        err.response?.data?.detail ||
          err.message ||
          "Scan failed. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">New scan</h1>

      <div className="grid items-start gap-6 lg:grid-cols-5">
        <div className="space-y-4 rounded-2xl bg-white p-5 lg:col-span-3">
          <div className="flex h-80 items-center justify-center overflow-hidden rounded-2xl bg-green-950 text-white">
            {preview ? (
              <img
                src={preview}
                alt="Crop"
                className="h-full w-full object-contain"
              />
            ) : (
              <p className="text-sm">
                Upload an image or wait for rover photo...
              </p>
            )}
          </div>

          <label className="block text-sm font-semibold">
            Upload crop image
            <input
              type="file"
              accept="image/*"
              onChange={selectImage}
              className="mt-2 block w-full text-sm"
            />
          </label>

          <h2 className="text-lg font-semibold">Which crop is it?</h2>

          <div className="flex gap-2">
            {["tomato", "potato"].map((c) => (
              <button
                key={c}
                onClick={() => setCrop(c)}
                className={`rounded-full border px-5 py-2 capitalize ${
                  crop === c
                    ? "border-brand bg-brand text-white"
                    : "border-gray-300 bg-white"
                }`}
              >
                {c}
              </button>
            ))}
          </div>

          <label className="block text-sm font-semibold">
            Farm location
            <input
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="Village, district, state"
              className="mt-2 w-full rounded-xl border border-gray-300 p-3"
            />
          </label>

          <label className="block text-sm font-semibold">
            What would you like to know?
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              rows={3}
              className="mt-2 w-full rounded-xl border border-gray-300 p-3"
            />
          </label>
          <label className="block text-sm font-semibold">
            choose your language
            <textarea
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              rows={1}
              className="mt-2 w-full rounded-xl border border-gray-300 p-3"
            />
          </label>

          {error && <p className="text-sm text-red-700">{error}</p>}

          <button
            disabled={!file || !location.trim() || !question.trim() || loading}
            onClick={analyse}
            className="w-full rounded-xl bg-brand p-4 font-semibold text-white disabled:opacity-40"
          >
            {loading ? "Uploading and analysing..." : "Analyse crop →"}
          </button>
        </div>

        <div className="lg:col-span-2">
          <ScanHistory />
        </div>
      </div>
    </div>
  );
}
