
import { useEffect, useState } from "react";
import {
  getIssues,
  createIssue,
  updateIssue,
} from "./api";

export default function App() {
  const [issues, setIssues] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function loadIssues() {
    try {
      setError("");
      const data = await getIssues();
      setIssues(data);
    } catch (err) {
      setError(err.message || "Unable to load issues.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadIssues();
  }, []);

  async function handleCreateIssue(e) {
    e.preventDefault();

    if (!title.trim() || !description.trim()) {
      setError("Please enter a title and description.");
      return;
    }

    try {
      setSubmitting(true);
      setError("");

      await createIssue({
        title: title.trim(),
        description: description.trim(),
      });

      setTitle("");
      setDescription("");

      await loadIssues();
    } catch (err) {
      setError(err.message || "Unable to create issue.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleStatusChange(issueId, status) {
    try {
      setError("");

      const updated = await updateIssue(issueId, { status });

      setIssues((current) =>
        current.map((issue) =>
          issue.id === issueId ? updated : issue
        )
      );
    } catch (err) {
      setError(err.message || "Unable to update issue.");
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-white">
      <div className="mx-auto max-w-6xl space-y-8">

        <header>
          <h1 className="text-3xl font-bold">SignalDesk</h1>
          <p className="mt-2 text-slate-400">
            AI-Powered Issue Management System
          </p>
        </header>

        {error && (
          <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-300">
            {error}
          </div>
        )}

        <section className="grid gap-4 sm:grid-cols-3">
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <p className="text-sm text-slate-400">Total Issues</p>
            <h2 className="mt-2 text-3xl font-bold">
              {issues.length}
            </h2>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <p className="text-sm text-slate-400">Open Issues</p>
            <h2 className="mt-2 text-3xl font-bold">
              {issues.filter((i) => i.status === "Open").length}
            </h2>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <p className="text-sm text-slate-400">Resolved Issues</p>
            <h2 className="mt-2 text-3xl font-bold">
              {issues.filter((i) => i.status === "Resolved").length}
            </h2>
          </div>
        </section>

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="mb-5 text-xl font-semibold">
            Create New Issue
          </h2>

          <form onSubmit={handleCreateIssue} className="space-y-4">
            <input
              className="w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-blue-500"
              placeholder="Issue title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />

            <textarea
              className="min-h-28 w-full rounded-lg border border-slate-700 bg-slate-950 p-3 outline-none focus:border-blue-500"
              placeholder="Describe the issue..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
            />

            <button
              type="submit"
              disabled={submitting}
              className="rounded-lg bg-blue-600 px-5 py-3 font-medium hover:bg-blue-500 disabled:opacity-50"
            >
              {submitting ? "Creating..." : "Create Issue"}
            </button>
          </form>
        </section>

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
          <div className="mb-5 flex items-center justify-between">
            <h2 className="text-xl font-semibold">Issue Management</h2>

            <button
              onClick={loadIssues}
              className="rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800"
            >
              Refresh
            </button>
          </div>

          {loading ? (
            <p className="text-slate-400">Loading issues...</p>
          ) : issues.length === 0 ? (
            <p className="text-slate-400">
              No issues found. Create your first issue.
            </p>
          ) : (
            <div className="space-y-4">
              {issues.map((issue) => (
                <article
                  key={issue.id}
                  className="rounded-lg border border-slate-800 bg-slate-950 p-5"
                >
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    <div className="min-w-0 flex-1">
                      <h3 className="font-semibold">
                        #{issue.id} — {issue.title}
                      </h3>

                      <p className="mt-2 text-sm text-slate-400">
                        {issue.description}
                      </p>

                      <div className="mt-3 flex flex-wrap gap-3 text-sm text-slate-400">
                        <span>
                          Category: {issue.category || "Unclassified"}
                        </span>
                        <span>
                          Confidence:{" "}
                          {issue.confidence != null
                            ? `${(issue.confidence * 100).toFixed(1)}%`
                            : "N/A"}
                        </span>
                        <span>Priority: {issue.priority}</span>
                      </div>

                      <p className="mt-2 text-xs text-slate-500">
                        Created:{" "}
                        {new Date(issue.created_at).toLocaleString()}
                      </p>
                    </div>

                    <select
                      value={issue.status}
                      onChange={(e) =>
                        handleStatusChange(issue.id, e.target.value)
                      }
                      className="rounded-lg border border-slate-700 bg-slate-900 p-2 text-sm"
                    >
                      <option value="Open">Open</option>
                      <option value="In Progress">In Progress</option>
                      <option value="Resolved">Resolved</option>
                    </select>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
