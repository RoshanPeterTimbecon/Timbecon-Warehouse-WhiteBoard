import { useEffect, useState } from "react";

import {
  getBoard,
  toggleLeave,
  swapEmployees,
  replaceDuty,
  saveTodayNote,
  getReviews,
  addReviewPerson,
  changeReviewCount,
} from "./api/boardApi";

import { FiMoreVertical } from "react-icons/fi";

import "./App.css";

function App() {
  const [board, setBoard] = useState(null);
  const [reviews, setReviews] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [openMenuEmployeeId, setOpenMenuEmployeeId] = useState(null);

  const [noteText, setNoteText] = useState("");
  const [newReviewName, setNewReviewName] = useState("");

  const [swapEmployeeId, setSwapEmployeeId] = useState(null);
  const [swapTargetId, setSwapTargetId] = useState("");

  const [replaceDutyType, setReplaceDutyType] = useState(null);
  const [replaceEmployeeId, setReplaceEmployeeId] = useState("");

  async function loadBoard() {
    try {
      const data = await getBoard();
      setBoard(data);
      setNoteText(data.note || "");
    } catch (err) {
      setError("Failed to load board data");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  async function loadReviews() {
    try {
      const data = await getReviews();
      setReviews(data);
    } catch (err) {
      console.error("Failed to load reviews", err);
    }
  }

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    loadBoard();
    loadReviews();
  }, []);

  if (loading) return <p>Loading board...</p>;
  if (error) return <p>{error}</p>;

  return (
    <div className="app">
      <h1>Warehouse Duty Board</h1>

      <div className="section">
        <h2>Current Duties</h2>

        {board.duties.length === 0 ? (
          <p>No duties assigned today</p>
        ) : (
          board.duties.map((duty) => (
            <div className="employee-row" key={duty.id}>
              <strong>{duty.duty_type}</strong>

              <span>
                {duty.employee
                  ? `${duty.employee.id} - ${duty.employee.name}`
                  : "Unassigned"}
              </span>

              <button
                onClick={() => {
                  setReplaceDutyType(duty.duty_type);
                  setReplaceEmployeeId("");
                }}
              >
                Replace
              </button>
            </div>
          ))
        )}
      </div>

      <div className="department-grid">
        {board.departments.map((department) => (
          <div className="department-card" key={department.id}>
            <h2>{department.name}</h2>

            {department.employees.map((employee) => (
              <div className="employee-row" key={employee.id}>
                <div>
                  {employee.id} - {employee.name}
                </div>

                <div className="employee-actions">
                  <button
                    className="menu-button"
                    onClick={() => {
                      setOpenMenuEmployeeId(
                        openMenuEmployeeId === employee.id ? null : employee.id
                      );
                    }}
                  >
                    <FiMoreVertical />
                  </button>

                  {openMenuEmployeeId === employee.id && (
                    <div className="dropdown-menu">
                      <button
                        onClick={async () => {
                          await toggleLeave(employee.id);
                          setOpenMenuEmployeeId(null);
                          await loadBoard();
                        }}
                      >
                        On Leave
                      </button>

                      <button
                        onClick={() => {
                          setSwapEmployeeId(employee.id);
                          setSwapTargetId("");
                          setOpenMenuEmployeeId(null);
                        }}
                      >
                        Swap
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        ))}
      </div>

      <div className="section">
        <h2>On Leave</h2>

        {board.on_leave.length === 0 ? (
          <p>No employees on leave</p>
        ) : (
          board.on_leave.map((employee) => (
            <div className="employee-row" key={employee.id}>
              <span>
                {employee.id} - {employee.name}
              </span>

              <button
                onClick={async () => {
                  await toggleLeave(employee.id);
                  await loadBoard();
                }}
              >
                Return
              </button>
            </div>
          ))
        )}
      </div>

      <div className="section">
        <h2>Today's Note</h2>

        <textarea
          className="note-textarea"
          value={noteText}
          onChange={(e) => setNoteText(e.target.value)}
          rows={5}
        />

        <button
          onClick={async () => {
            await saveTodayNote(noteText);
            await loadBoard();
          }}
        >
          Save Note
        </button>
      </div>

      <div className="section">
        <h2>Reviews</h2>

        <div className="review-add-row">
          <input
            value={newReviewName}
            onChange={(e) => setNewReviewName(e.target.value)}
            placeholder="Enter name"
          />

          <button
            onClick={async () => {
              if (!newReviewName.trim()) return;

              await addReviewPerson(newReviewName.trim());
              setNewReviewName("");
              await loadReviews();
            }}
          >
            Add
          </button>
        </div>

        {reviews.length === 0 ? (
          <p>No review records yet</p>
        ) : (
          reviews.map((review) => (
            <div className="employee-row" key={review.id}>
              <span>{review.name}</span>

              <strong>{review.review_count}</strong>

              <div>
                <button
                  onClick={async () => {
                    await changeReviewCount(review.id, 1);
                    await loadReviews();
                  }}
                >
                  +
                </button>

                <button
                  onClick={async () => {
                    await changeReviewCount(review.id, -1);
                    await loadReviews();
                  }}
                >
                  -
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {swapEmployeeId && (
        <div className="modal-backdrop">
          <div className="modal">
            <h3>Swap Employee</h3>

            <input
              value={swapTargetId}
              onChange={(e) => setSwapTargetId(e.target.value)}
              placeholder="Enter employee ID"
            />

            <div className="modal-actions">
              <button
                onClick={async () => {
                  if (!swapTargetId) return;

                  await swapEmployees(swapEmployeeId, Number(swapTargetId));

                  setSwapEmployeeId(null);
                  setSwapTargetId("");

                  await loadBoard();
                }}
              >
                Swap
              </button>

              <button
                onClick={() => {
                  setSwapEmployeeId(null);
                  setSwapTargetId("");
                }}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {replaceDutyType && (
        <div className="modal-backdrop">
          <div className="modal">
            <h3>Replace Duty</h3>

            <p>
              Duty: <strong>{replaceDutyType}</strong>
            </p>

            <input
              value={replaceEmployeeId}
              onChange={(e) => setReplaceEmployeeId(e.target.value)}
              placeholder="Enter employee ID"
            />

            <div className="modal-actions">
              <button
                onClick={async () => {
                  if (!replaceEmployeeId) return;

                  await replaceDuty(replaceDutyType, Number(replaceEmployeeId));

                  setReplaceDutyType(null);
                  setReplaceEmployeeId("");

                  await loadBoard();
                }}
              >
                Replace
              </button>

              <button
                onClick={() => {
                  setReplaceDutyType(null);
                  setReplaceEmployeeId("");
                }}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
