import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

const boardApi = axios.create({
  baseURL: API_BASE_URL,
});

export async function getBoard() {
  const response = await boardApi.get("/board");
  return response.data;
}

export async function toggleLeave(employeeId) {
  const response = await axios.post(`${API_BASE_URL}/employees/${employeeId}/toggle-leave`);
  return response.data;
}

export async function swapEmployees(employeeId1, employeeId2) {
  const response = await axios.post(`${API_BASE_URL}/employees/swap`, {
    employee_id_1: employeeId1,
    employee_id_2: employeeId2,
  });

  return response.data;
}

export async function replaceDuty(dutyType, employeeId) {
  const response = await axios.post(`${API_BASE_URL}/duties/replace`, {
    duty_type: dutyType,
    employee_id: employeeId,
  });

  return response.data;
}

export async function saveTodayNote(noteText) {
  const response = await axios.post(`${API_BASE_URL}/notes/today`, {
    note_text: noteText,
  });

  return response.data;
}

export async function getReviews() {
  const response = await axios.get(`${API_BASE_URL}/reviews`);
  return response.data;
}

export async function addReviewPerson(name) {
  const response = await axios.post(`${API_BASE_URL}/reviews`, {
    name,
  });

  return response.data;
}

export async function changeReviewCount(reviewId, amount) {
  const response = await axios.post(
    `${API_BASE_URL}/reviews/${reviewId}/change`,
    {
      amount,
    }
  );

  return response.data;
}

export default boardApi;
