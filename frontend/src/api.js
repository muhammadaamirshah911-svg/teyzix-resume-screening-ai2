const BASE_URL = "http://127.0.0.1:5000/api";

async function handleResponse(res) {
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Request failed with status ${res.status}`);
  }
  return data;
}

export async function uploadResumes(files) {
  const formData = new FormData();
  for (const file of files) {
    formData.append("files", file);
  }
  const res = await fetch(`${BASE_URL}/resumes/upload`, {
    method: "POST",
    body: formData,
  });
  return handleResponse(res);
}

export async function listResumes() {
  const res = await fetch(`${BASE_URL}/resumes`);
  return handleResponse(res);
}

export async function getResume(id) {
  const res = await fetch(`${BASE_URL}/resumes/${id}`);
  return handleResponse(res);
}

export async function clearResumes() {
  const res = await fetch(`${BASE_URL}/resumes`, { method: "DELETE" });
  return handleResponse(res);
}

export async function submitJob(title, description) {
  const res = await fetch(`${BASE_URL}/jobs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, description }),
  });
  return handleResponse(res);
}

export async function listJobs() {
  const res = await fetch(`${BASE_URL}/jobs`);
  return handleResponse(res);
}

export async function runRanking(jobId, weights) {
  const res = await fetch(`${BASE_URL}/rank/${jobId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(weights ? { weights } : {}),
  });
  return handleResponse(res);
}

export async function getRanking(jobId) {
  const res = await fetch(`${BASE_URL}/rank/${jobId}`);
  return handleResponse(res);
}

export function exportRankingUrl(jobId) {
  return `${BASE_URL}/rank/${jobId}/export`;
}

export async function getInterviewQuestions(candidateId, jobId) {
  const res = await fetch(
    `${BASE_URL}/candidate/${candidateId}/interview-questions?jd_id=${jobId}`
  );
  return handleResponse(res);
}

export async function getSkillGap(candidateId, jobId) {
  const res = await fetch(
    `${BASE_URL}/candidate/${candidateId}/skill-gap?jd_id=${jobId}`
  );
  return handleResponse(res);
}
