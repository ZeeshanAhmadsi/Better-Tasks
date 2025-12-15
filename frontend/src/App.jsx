import React, { useEffect, useState } from "react";

const emptyTask = { title: "", description: "" };

function App() {
  const [tasks, setTasks] = useState([]);
  const [form, setForm] = useState(emptyTask);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    setLoading(true);
    setError("");
    try {
      const resp = await fetch("/api/tasks");
      if (!resp.ok) throw new Error("Failed to load tasks");
      const data = await resp.json();
      setTasks(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const payload = { ...form };
    if (!payload.title.trim()) {
      setError("Title is required");
      return;
    }

    try {
      const isEdit = Boolean(editingId);
      const resp = await fetch(
        isEdit ? `/api/tasks/${editingId}` : "/api/tasks",
        {
          method: isEdit ? "PUT" : "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      );
      if (!resp.ok) throw new Error("Save failed");
      setForm(emptyTask);
      setEditingId(null);
      await fetchTasks();
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (task) => {
    setEditingId(task.id);
    setForm({ title: task.title, description: task.description || "" });
  };

  const handleDelete = async (id) => {
    setError("");
    try {
      const resp = await fetch(`/api/tasks/${id}`, { method: "DELETE" });
      if (!resp.ok) throw new Error("Delete failed");
      await fetchTasks();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <main className="container">
      <h1>Tasks</h1>
      {error && <div className="error">{error}</div>}
      <form className="card" onSubmit={handleSubmit}>
        <h2>{editingId ? "Edit task" : "Add task"}</h2>
        <label>
          Title
          <input
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            placeholder="Task title"
          />
        </label>
        <label>
          Description
          <textarea
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            placeholder="Optional details"
          />
        </label>
        <button type="submit" disabled={loading}>
          {editingId ? "Update" : "Create"}
        </button>
        {editingId && (
          <button
            type="button"
            className="secondary"
            onClick={() => {
              setEditingId(null);
              setForm(emptyTask);
            }}
          >
            Cancel
          </button>
        )}
      </form>

      <section className="list">
        {loading ? (
          <p>Loading…</p>
        ) : tasks.length === 0 ? (
          <p>No tasks yet.</p>
        ) : (
          tasks.map((task) => (
            <article key={task.id} className="card">
              <header className="task-header">
                <div>
                  <strong>{task.title}</strong>
                  <p className="muted">{task.description}</p>
                </div>
                <div className="actions">
                  <button onClick={() => startEdit(task)}>Edit</button>
                  <button className="danger" onClick={() => handleDelete(task.id)}>
                    Delete
                  </button>
                </div>
              </header>
            </article>
          ))
        )}
      </section>
    </main>
  );
}

export default App;

