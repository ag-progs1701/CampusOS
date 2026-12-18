"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { apiFetch } from "../../../lib/api";

interface Subject {
  id: number;
  semester_id: number;
  code: string;
  name: string;
  credits: number;
  target_attendance_pct: number;
}

interface AttendanceLog {
  id: number;
  subject_id: number;
  date: string;
  status: "present" | "absent" | "cancelled";
  notes: string | null;
}

interface Assignment {
  id: number;
  subject_id: number;
  title: string;
  assignment_type: string;
  priority: number;
  due_date: string;
  status: "Pending" | "Submitted";
  weight_pct: number | null;
  score: number | null;
}

type TabKey = "attendance" | "grades";

export default function SubjectDetailPage() {
  const params = useParams();
  const subjectId = params?.id as string;

  const [activeTab, setActiveTab] = useState<TabKey>("attendance");
  const [subject, setSubject] = useState<Subject | null>(null);
  const [attendanceLogs, setAttendanceLogs] = useState<AttendanceLog[]>([]);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [marking, setMarking] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    if (!subjectId) return;
    try {
      const [subjRes, attRes, assignRes] = await Promise.all([
        apiFetch(`/v1/subjects/${subjectId}`),
        apiFetch(`/v1/subjects/${subjectId}/attendance`),
        apiFetch(`/v1/assignments?subject_id=${subjectId}`),
      ]);
      if (subjRes.ok) setSubject(await subjRes.json());
      if (attRes.ok) setAttendanceLogs(await attRes.json());
      if (assignRes.ok) setAssignments(await assignRes.json());
    } catch {
      // Keep current state on network error
    } finally {
      setLoading(false);
    }
  }, [subjectId]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  async function handleMarkToday(statusCode: "P" | "A" | "C") {
    if (!subjectId || marking) return;
    setMarking(true);
    setFeedback(null);

    try {
      const res = await apiFetch(`/v1/subjects/${subjectId}/attendance`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ status: statusCode }),
      });

      if (res.ok) {
        const created: AttendanceLog = await res.json();
        setAttendanceLogs((prev) => [created, ...prev]);
        setFeedback(`Marked today's attendance as ${created.status}.`);
      } else {
        const err = await res.json().catch(() => ({}));
        setFeedback(err.detail || "Could not log attendance.");
      }
    } catch {
      setFeedback("Network error while logging attendance.");
    } finally {
      setMarking(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-6 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl space-y-6">
        <header className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          {loading ? (
            <p className="text-sm text-slate-500">Loading subject...</p>
          ) : subject ? (
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
                  {subject.code} &bull; {subject.credits} Credits
                </p>
                <h1 className="mt-1 text-2xl font-bold text-slate-900">
                  {subject.name}
                </h1>
              </div>

              {/* Mark Today Immediate-Action Buttons */}
              <div
                className="flex flex-wrap items-center gap-2"
                role="group"
                aria-label="Mark today's attendance"
              >
                <span className="mr-1 text-xs font-medium text-slate-600">
                  Mark Today:
                </span>
                <button
                  type="button"
                  disabled={marking}
                  onClick={() => handleMarkToday("P")}
                  aria-label="Mark today as Present"
                  className="rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-emerald-700 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:ring-offset-2 disabled:opacity-50"
                >
                  Present (P)
                </button>
                <button
                  type="button"
                  disabled={marking}
                  onClick={() => handleMarkToday("A")}
                  aria-label="Mark today as Absent"
                  className="rounded-lg bg-rose-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-rose-700 focus:outline-none focus:ring-2 focus:ring-rose-500 focus:ring-offset-2 disabled:opacity-50"
                >
                  Absent (A)
                </button>
                <button
                  type="button"
                  disabled={marking}
                  onClick={() => handleMarkToday("C")}
                  aria-label="Mark today as Cancelled"
                  className="rounded-lg bg-slate-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-slate-500 focus:ring-offset-2 disabled:opacity-50"
                >
                  Cancelled (C)
                </button>
              </div>
            </div>
          ) : (
            <p className="text-sm text-red-600">Subject not found.</p>
          )}

          {feedback && (
            <p
              role="status"
              className="mt-3 rounded-lg bg-slate-100 px-3 py-2 text-xs font-medium text-slate-800"
            >
              {feedback}
            </p>
          )}
        </header>

        {/* Tabbed Interface */}
        <section className="rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div
            role="tablist"
            aria-label="Subject details"
            className="flex border-b border-slate-200 px-4"
          >
            <button
              type="button"
              role="tab"
              id="tab-attendance"
              aria-selected={activeTab === "attendance"}
              aria-controls="panel-attendance"
              onClick={() => setActiveTab("attendance")}
              className={`border-b-2 px-4 py-3 text-sm font-medium transition ${
                activeTab === "attendance"
                  ? "border-indigo-600 text-indigo-600"
                  : "border-transparent text-slate-600 hover:text-slate-900"
              }`}
            >
              Attendance Log
            </button>
            <button
              type="button"
              role="tab"
              id="tab-grades"
              aria-selected={activeTab === "grades"}
              aria-controls="panel-grades"
              onClick={() => setActiveTab("grades")}
              className={`border-b-2 px-4 py-3 text-sm font-medium transition ${
                activeTab === "grades"
                  ? "border-indigo-600 text-indigo-600"
                  : "border-transparent text-slate-600 hover:text-slate-900"
              }`}
            >
              Grade History
            </button>
          </div>

          <div className="p-5">
            {activeTab === "attendance" ? (
              <div
                role="tabpanel"
                id="panel-attendance"
                aria-labelledby="tab-attendance"
              >
                {attendanceLogs.length === 0 ? (
                  <p className="text-sm text-slate-500">
                    No attendance logs recorded yet.
                  </p>
                ) : (
                  <ul className="divide-y divide-slate-100">
                    {attendanceLogs.map((log) => (
                      <li
                        key={log.id}
                        className="flex items-center justify-between py-3 text-sm"
                      >
                        <span className="font-medium text-slate-800">
                          {log.date}
                        </span>
                        <span
                          className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${
                            log.status === "present"
                              ? "bg-emerald-100 text-emerald-800"
                              : log.status === "absent"
                                ? "bg-rose-100 text-rose-800"
                                : "bg-slate-100 text-slate-700"
                          }`}
                        >
                          {log.status}
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            ) : (
              <div
                role="tabpanel"
                id="panel-grades"
                aria-labelledby="tab-grades"
              >
                {assignments.length === 0 ? (
                  <p className="text-sm text-slate-500">
                    No assignments or grades recorded yet.
                  </p>
                ) : (
                  <ul className="divide-y divide-slate-100">
                    {assignments.map((item) => (
                      <li
                        key={item.id}
                        className="flex flex-col gap-1 py-3 text-sm sm:flex-row sm:items-center sm:justify-between"
                      >
                        <div>
                          <p className="font-medium text-slate-900">
                            {item.title}
                          </p>
                          <p className="text-xs capitalize text-slate-500">
                            {item.assignment_type} &bull; {item.status}
                          </p>
                        </div>
                        <div className="text-right">
                          <span className="font-semibold text-slate-900">
                            {item.score !== null ? `${item.score}%` : "Ungraded"}
                          </span>
                          {item.weight_pct !== null && (
                            <p className="text-xs text-slate-500">
                              Weight: {item.weight_pct}%
                            </p>
                          )}
                        </div>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>
        </section>
      </div>
    </main>
  );
}
