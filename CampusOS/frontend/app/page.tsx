"use client";

import React, { useEffect, useState } from "react";
import { apiFetch } from "../lib/api";

interface AlertItem {
  id: string;
  source: "assignment" | "attendance";
  severity: "critical" | "high" | "medium";
  priority_score: number;
  title: string;
  message: string;
  metadata: Record<string, unknown>;
}

interface SemesterGPA {
  semester_id: number;
  semester_name: string;
  credits_counted: number;
  sgpa: number;
}

interface GPASummary {
  cgpa: number;
  total_credits: number;
  semesters: SemesterGPA[];
}

export default function DashboardPage() {
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [gpaSummary, setGpaSummary] = useState<GPASummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadDashboard() {
      try {
        const [alertsRes, gpaRes] = await Promise.all([
          apiFetch("/v1/dashboard/alerts"),
          apiFetch("/v1/gpa/summary"),
        ]);
        if (alertsRes.ok) {
          setAlerts(await alertsRes.json());
        }
        if (gpaRes.ok) {
          setGpaSummary(await gpaRes.json());
        }
      } catch {
        // Keep empty state on network error
      } finally {
        setLoading(false);
      }
    }

    loadDashboard();
  }, []);

  const focusAlerts = alerts.filter((a) => a.source === "assignment");
  const riskAlerts = alerts.filter((a) => a.source === "attendance");

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-6 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
              CampusOS Dashboard
            </h1>
            <p className="text-sm text-slate-600">
              Your daily academic focus, attendance health, and GPA trajectory.
            </p>
          </div>
        </header>

        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {/* Card 1: Today's Focus */}
          <section className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">
                Today&apos;s Focus
              </h2>
              <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
                {focusAlerts.length} due
              </span>
            </div>

            {loading ? (
              <p className="text-sm text-slate-500">Loading tasks...</p>
            ) : focusAlerts.length === 0 ? (
              <p className="text-sm text-slate-500">
                No urgent assignments due in the next 24 hours.
              </p>
            ) : (
              <ul className="space-y-3">
                {focusAlerts.map((item) => (
                  <li
                    key={item.id}
                    className="rounded-xl border border-slate-100 bg-slate-50 p-3"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-sm font-medium text-slate-900">
                        {item.title}
                      </p>
                      <span
                        className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold ${
                          item.severity === "critical"
                            ? "bg-red-100 text-red-700"
                            : "bg-amber-100 text-amber-800"
                        }`}
                      >
                        {item.severity === "critical" ? "Overdue" : "Due <24h"}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-600">{item.message}</p>
                  </li>
                ))}
              </ul>
            )}
          </section>

          {/* Card 2: Academic Risks */}
          <section className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">
                Academic Risks
              </h2>
              <span className="rounded-full bg-rose-50 px-2.5 py-0.5 text-xs font-medium text-rose-700">
                {riskAlerts.length} alerts
              </span>
            </div>

            {loading ? (
              <p className="text-sm text-slate-500">Checking attendance...</p>
            ) : riskAlerts.length === 0 ? (
              <p className="text-sm text-slate-500">
                All subjects are above the 75% attendance threshold.
              </p>
            ) : (
              <ul className="space-y-3">
                {riskAlerts.map((item) => {
                  const pct = Number(item.metadata?.attendance_pct ?? 0);
                  return (
                    <li
                      key={item.id}
                      className="rounded-xl border border-slate-100 bg-slate-50 p-3"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <p className="text-sm font-medium text-slate-900">
                          {item.title}
                        </p>
                        <span
                          className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold ${
                            item.severity === "critical"
                              ? "bg-red-100 text-red-700"
                              : "bg-amber-100 text-amber-800"
                          }`}
                        >
                          {item.severity === "critical" ? "Critical" : "Warning"}
                        </span>
                      </div>
                      <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-200">
                        <div
                          className={`h-full rounded-full ${
                            item.severity === "critical"
                              ? "bg-red-500"
                              : "bg-amber-500"
                          }`}
                          style={{ width: `${Math.min(100, Math.max(0, pct))}%` }}
                        />
                      </div>
                      <p className="mt-1.5 text-xs text-slate-600">
                        {item.message}
                      </p>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          {/* Card 3: GPA Trajectory Monitor */}
          <section className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:col-span-2 lg:col-span-1">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">
                GPA Trajectory Monitor
              </h2>
              <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-medium text-emerald-700">
                CGPA
              </span>
            </div>

            {loading ? (
              <p className="text-sm text-slate-500">Calculating GPA...</p>
            ) : !gpaSummary ? (
              <p className="text-sm text-slate-500">
                No GPA data available yet.
              </p>
            ) : (
              <div className="space-y-4">
                <div className="flex items-baseline justify-between rounded-xl bg-slate-900 p-4 text-white">
                  <div>
                    <p className="text-xs uppercase tracking-wider text-slate-300">
                      Cumulative GPA
                    </p>
                    <p className="mt-1 text-3xl font-bold">
                      {gpaSummary.cgpa.toFixed(2)}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-xs text-slate-300">Credits</p>
                    <p className="text-lg font-semibold">
                      {gpaSummary.total_credits}
                    </p>
                  </div>
                </div>

                <ul className="space-y-2">
                  {gpaSummary.semesters.map((sem) => (
                    <li
                      key={sem.semester_id}
                      className="flex items-center justify-between rounded-lg border border-slate-100 px-3 py-2 text-sm"
                    >
                      <span className="font-medium text-slate-800">
                        {sem.semester_name}
                      </span>
                      <span className="font-semibold text-slate-900">
                        {sem.sgpa.toFixed(2)} SGPA
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </section>
        </div>
      </div>
    </main>
  );
}
