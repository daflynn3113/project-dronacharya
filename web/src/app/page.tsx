"use client";

import React, { useState } from "react";

interface K12Result {
  local_grade_label: string;
  board_code: string;
  school_stage_name: string;
  tuition_fee_usd: number;
  enrollment_status: string;
}

export default function DronacharyaPortal() {
  // Country K-12 Age-Agnostic State
  const [country, setCountry] = useState("IN");
  const [gradeLevel, setGradeLevel] = useState(10);
  const [birthYear, setBirthYear] = useState(1990);
  const [k12Result, setK12Result] = useState<K12Result | null>(null);

  // Sanskrit / Vedic Reader State
  const [showIAST, setShowIAST] = useState(true);
  const [showSandhi, setShowSandhi] = useState(true);

  // Dronacharya AI Socratic Tutor State
  const [question, setQuestion] = useState("");
  const [aiResponse, setAiResponse] = useState<string | null>(null);
  const [loadingAI, setLoadingAI] = useState(false);

  const handleK12Enroll = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await fetch("/api/v1/k12/enroll", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          birth_year: Number(birthYear),
          universal_grade_level: Number(gradeLevel),
          country_code: country,
        }),
      });
      if (res.ok) {
        setK12Result(await res.json());
      }
    } catch {
      // Fallback preview when backend server is offline
      const labels: Record<string, string> = {
        IN: `Class ${gradeLevel} (NCERT / NEP 2020)`,
        US: `${gradeLevel}th Grade (US Common Core)`,
        GB: `Year ${Number(gradeLevel) + 1} (UK National / GCSE)`,
        AU: `Year ${gradeLevel} (Australian ACARA)`,
      };
      setK12Result({
        local_grade_label: labels[country] || `Grade ${gradeLevel}`,
        board_code: country,
        school_stage_name: "Age-Agnostic Open Schooling",
        tuition_fee_usd: 0,
        enrollment_status: "ACTIVE",
      });
    }
  };

  const handleAskTutor = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;
    setLoadingAI(true);
    try {
      const res = await fetch("/api/v1/ai/tutor/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          course_id: "iks-rv-101",
          question,
          language: "en",
        }),
      });
      const data = await res.json();
      setAiResponse(data.guidance || data.detail?.message);
    } catch {
      setAiResponse(
        `Socratic Guide: Let's examine '${question}' step by step. Notice how the root verb and meter structure the meaning.`
      );
    } finally {
      setLoadingAI(false);
    }
  };

  return (
    <main className="min-h-screen max-w-6xl mx-auto px-6 py-10 space-y-10">
      {/* Header Banner */}
      <header className="border-b border-slate-800 pb-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <span className="text-xs uppercase tracking-widest text-amber-400 font-semibold">
            100% Tuition-Free • Ad-Free • Open to All Ages
          </span>
          <h1 className="text-3xl font-bold mt-1 text-white">
            Project Dronacharya
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Global K–12 by Country • Technical & Non-Technical Degrees • Sanskrit, 4 Vedas & Ancient Indian Sciences
          </p>
        </div>
        <div className="bg-emerald-950/60 border border-emerald-700/50 px-4 py-2 rounded-lg text-sm">
          <p className="text-emerald-300 font-medium">Scholarship Status: ACTIVE (100% Waiver)</p>
          <p className="text-slate-400 text-xs">Maintained with CGPA ≥ 2.00 / 4.00</p>
        </div>
      </header>

      {/* Grid Section: Country K-12 & Sanskrit Explorer */}
      <div className="grid md:grid-cols-2 gap-8">
        {/* Module 1: Age-Agnostic Country K-12 Open Schooling */}
        <section className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
          <h2 className="text-xl font-semibold text-amber-300">
            1. Open Schooling (Country-Specific K–12)
          </h2>
          <p className="text-sm text-slate-400">
            Age is never a barrier. Whether you are 10, 36, or 70, select your country and grade level to begin free schooling.
          </p>

          <form onSubmit={handleK12Enroll} className="space-y-3">
            <div>
              <label className="block text-xs text-slate-400 mb-1">Country Curriculum</label>
              <select
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm"
              >
                <option value="IN">India (NCERT / NEP 2020)</option>
                <option value="US">United States (Common Core)</option>
                <option value="GB">United Kingdom (Key Stages / GCSE)</option>
                <option value="AU">Australia (ACARA)</option>
              </select>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-slate-400 mb-1">Grade Level (1–12)</label>
                <input
                  type="number"
                  min={1}
                  max={12}
                  value={gradeLevel}
                  onChange={(e) => setGradeLevel(Number(e.target.value))}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1">Birth Year (No Age Limit)</label>
                <input
                  type="number"
                  min={1920}
                  max={2022}
                  value={birthYear}
                  onChange={(e) => setBirthYear(Number(e.target.value))}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm"
                />
              </div>
            </div>

            <button
              type="submit"
              className="w-full bg-amber-500 hover:bg-amber-400 text-slate-950 font-semibold py-2 rounded-lg text-sm transition"
            >
              Enroll Tuition-Free ($0.00)
            </button>
          </form>

          {k12Result && (
            <div className="bg-slate-800/80 border border-slate-700 rounded-lg p-3 text-sm space-y-1">
              <p className="text-emerald-400 font-semibold">
                Enrolled: {k12Result.local_grade_label} ({k12Result.board_code})
              </p>
              <p className="text-slate-300 text-xs">Stage: {k12Result.school_stage_name}</p>
              <p className="text-slate-400 text-xs">Tuition Fee: $0.00 USD</p>
            </div>
          )}
        </section>

        {/* Module 2: Classical Sanskrit & Vedic Corpus Reader */}
        <section className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold text-amber-300">
              2. Rig Veda & Sanskrit Reader
            </h2>
            <div className="flex gap-2 text-xs">
              <button
                onClick={() => setShowIAST(!showIAST)}
                className="px-2 py-1 rounded bg-slate-800 border border-slate-700 hover:border-amber-400"
              >
                {showIAST ? "Hide IAST" : "Show IAST"}
              </button>
              <button
                onClick={() => setShowSandhi(!showSandhi)}
                className="px-2 py-1 rounded bg-slate-800 border border-slate-700 hover:border-amber-400"
              >
                {showSandhi ? "Hide Sandhi" : "Show Sandhi"}
              </button>
            </div>
          </div>

          <div className="bg-slate-950 border border-slate-800 rounded-lg p-4 space-y-3">
            <div className="flex justify-between text-xs text-slate-400">
              <span>Rig Veda • Mandala 1, Sukta 1, Mantra 1</span>
              <span>Chandas: Gayatri</span>
            </div>

            <p className="font-devanagari text-2xl text-amber-200 leading-relaxed">
              अग्निमीळे पुरोहितं यज्ञस्य देवमृत्विजम् । होतारं रत्नधातमम् ॥
            </p>

            {showIAST && (
              <p className="text-sm italic text-slate-300">
                agnimīḷe purohitaṃ yajñasya devamṛtvijam | hotāraṃ ratnadhātamam ||
              </p>
            )}

            {showSandhi && (
              <div className="pt-2 border-t border-slate-800">
                <p className="text-xs text-slate-400 mb-1">Padapatha (Sandhi Split):</p>
                <div className="flex flex-wrap gap-1.5 font-devanagari text-xs">
                  {["अग्निम्", "ईळे", "पुरः-हितम्", "यज्ञस्य", "देवम्", "ऋत्विजम्", "होतारम्", "रत्न-धातमम्"].map(
                    (word) => (
                      <span
                        key={word}
                        className="bg-slate-800 text-amber-100 px-2 py-0.5 rounded"
                      >
                        {word}
                      </span>
                    )
                  )}
                </div>
              </div>
            )}

            <p className="text-xs text-slate-300 pt-2 border-t border-slate-800">
              <strong>Meaning:</strong> I laud Agni, the chosen Priest, God, minister of sacrifice, the hotar, lavishest of wealth.
            </p>
          </div>
        </section>
      </div>

      {/* Module 3: Dronacharya AI Socratic Tutor */}
      <section className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
        <h2 className="text-xl font-semibold text-amber-300">
          3. Dronacharya AI Socratic Tutor (Locked Automatically During Exams)
        </h2>
