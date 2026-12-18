"use client";

import React, { useEffect, useState } from "react";
import { apiFetch } from "../lib/api";

interface Subject {
  id: number;
  code: string;
  name: string;
}

interface Assignment {
  id: number;
  subject_id: number;
  title: string;
  assignment_type: string;
  priority: number;
  description: string | null;
  due_date: string;
  status: "Pending" | "Submitted";
}

function getProximityStyles(dueDateIso: string, status: "Pending" | "Submitted") {
  if (status === "Submitted") {
    return {
      card: "border-emerald-200 bg-emerald-50/70",
      badge: "bg-emerald-100 text-emerald-800",
      label: "Submitted",
    };
  }

  const now = Date.now();
  const due = new Date(dueDateIso).getTime();
  const hoursRemaining = (due - now) / (1000 * 60 * 60);

  if (hoursRemaining <= 24) {
    return {
      card: "border-rose-300 bg-rose-50",
      badge: "bg-rose-100 text-rose-800",
      label: hoursRemaining < 0 ? "Overdue" : "Due < 24h",
    };
  }

  if (hoursRemaining <= 72) {
    return {
      card: "border-amber-300 bg-amber-50",
      badge: "bg-amber-100 text-amber-800",
      label: "Due < 3 days",
    };
  }

  return {
    card: "border-emerald-300 bg-emerald-50",
    badge: "bg-emerald-100 text-emerald-800",
    label: "On Track",
  };
}

export default function TasksPage() {
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>("All");
  const [subjectFilter, setSubjectFilter] = useState<string>("All");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadSubjects() {
      try {
        const res = await apiFetch("/v1/subjects");
        if (res.ok) setSubjects(await res.json());
      } catch {
        // Ignore network errors
      }
    }

    loadSubjects();
  }, []);

  useEffect(() => {
    async function loadAssignments() {
      setLoading(true);
      const params = new URLSearchParams();
      if (statusFilter !== "All") params.set("status", statusFilter);
      if (subjectFilter !== "All") params.set("subject_id", subjectFilter);

      const query = params.toString();
      const url = query ? `/v1/assignments?${query}` : "/v1/assignments";

      try {
        const res = await apiFetch(url);
        if (res.ok) setAssignments(await res.json());
      } catch {
        // Ignore network errors
      } finally {
        setLoading(false);
      }
    }

    loadAssignments();
  }, [statusFilter, subjectFilter]);

  const subjectMap = new Map(subjects.map((s) => [s.id, s]));

  return (
    <main className="min-h-screen bg-slate-50">
      {/* Sticky Filter Bar */}
      <div className="sticky top-0 z-10 border-b border-slate-200 bg-white/95 px-4 py-4 backdrop-blur sm:px-6 lg:px-8">
        <div className="mx-auto flex max-w-5xl flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <h1 className="text-xl font-bold text-slate-900 sm:text-2xl">
            Assignments &amp; Tasks
          </h1>

          <div className="flex flex-wrap items-center gap-3">
            <label className="flex items-center gap-2 text-sm text-slate-700">
              <span className="font-medium">Status:</span>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none"
              >
                <option value="All">All</option>
                <option value="Pending">Pending</option>
                <option value="Submitted">Submitted</option>
              </select>
            </label>

            <label className="flex items-center gap-2 text-sm text-slate-700">
              <span className="font-medium">Subject:</span>
              <select
                value={subjectFilter}
                onChange={(e) => setSubjectFilter(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none"
              >
                <option value="All">All Subjects</option>
                {subjects.map((subj) => (
                  <option key={subj.id} value={String(subj.id)}>
                    {subj.code} - {subj.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
        </div>
      </div>

      {/* Assignment List Cards */}
      <div className="mx-auto max-w-5xl px-4 py-6 sm:px-6 lg:px-8">
        {loading ? (
          <p className="text-sm text-slate-500">Loading assignments...</p>
        ) : assignments.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
            No assignments match the selected filters.
          </div>
        ) : (
          <ul className="space-y-4">
            {assignments.map((task) => {
              const styles = getProximityStyles(task.due_date, task.status);
              const subj = subjectMap.get(task.subject_id);

              return (
                <li
                  key={task.id}
                  className={`rounded-2xl border-2 p-5 shadow-sm transition ${styles.card}`}
                >
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        {subj && (
                          <span className="rounded-md bg-white/80 px-2 py-0.5 text-xs font-semibold text-slate-700">
                            {subj.code}
                          </span>
                        )}
                        <span className="text-xs font-medium capitalize text-slate-600">
                          {task.assignment_type} &bull; Priority {task.priority}/5
                        </span>
                      </div>
                      <h2 className="mt-1.5 text-lg font-semibold text-slate-900">
                        {task.title}
                      </h2>
                      {task.description && (
                        <p className="mt-1 text-sm text-slate-700">
                          {task.description}
                        </p>
                      )}
                    </div>

                    <div className="flex shrink-0 flex-col items-start gap-1 sm:items-end">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${styles.badge}`}
                      >
                        {styles.label}
                      </span>
                      <span className="text-xs font-medium text-slate-600">
                        Due: {new Date(task.due_date).toLocaleString()}
                      </span>
                    </div>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </main>
  );
}
