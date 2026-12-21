
const API_BASE_URL = "http://127.0.0.1:8000";

export async function getIssues() {
  const response = await fetch(`${API_BASE_URL}/issues`);

  if (!response.ok) {
    throw new Error("Failed to fetch issues");
  }

  return response.json();
}

export async function createIssue(issue) {
  const response = await fetch(`${API_BASE_URL}/issues`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      title: issue.title,
      description: issue.description,
    }),
  });

  if (!response.ok) {
    throw new Error("Failed to create issue");
  }

  return response.json();
}

export async function updateIssue(issueId, updates) {
  const response = await fetch(
    `${API_BASE_URL}/issues/${issueId}`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(updates),
    }
  );

  if (!response.ok) {
    throw new Error("Failed to update issue");
  }

  return response.json();
}
