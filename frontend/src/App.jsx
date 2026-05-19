import { useEffect, useState } from "react";
import { getBoard } from "./api/boardApi";
import "./App.css";

function App() {
  const [board, setBoard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadBoard() {
      try {
        const data = await getBoard();
        setBoard(data);
      } catch (err) {
        setError("Failed to load board data");
        console.error(err);
      } finally {
        setLoading(false);
      }
    }

    loadBoard();
  }, []);

  if (loading) return <p className="status-message">Loading board...</p>;
  if (error) return <p className="status-message error">{error}</p>;

  return (
    <main className="app">
      <header className="app-header">
        <h1>Warehouse Duty Board</h1>
      </header>

      <section className="department-grid" aria-label="Departments">
        {board.departments.map((department) => (
          <article className="department-card" key={department.id}>
            <h2>{department.name}</h2>

            <div className="employee-list">
              {department.employees.map((employee) => (
                <div className="employee-row" key={employee.id}>
                  <span className="employee-id">{employee.id}</span>
                  <span>{employee.name}</span>
                </div>
              ))}
            </div>
          </article>
        ))}
      </section>

      <section className="board-section">
        <h2>On Leave</h2>
        {board.on_leave.length === 0 ? (
          <p>No employees on leave</p>
        ) : (
          <div className="employee-list">
            {board.on_leave.map((employee) => (
              <div className="employee-row" key={employee.id}>
                <span className="employee-id">{employee.id}</span>
                <span>{employee.name}</span>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="board-section">
        <h2>Today's Note</h2>
        <p>{board.note || "No note added"}</p>
      </section>
    </main>
  );
}

export default App;
