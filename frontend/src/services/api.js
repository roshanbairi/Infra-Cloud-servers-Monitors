
const API_BASE_URL = "http://127.0.0.1:8000";

// Retrieve monitoring metrics
export async function fetchMetrics() {
  const response = await fetch(`${API_BASE_URL}/api/metrics`);

  if (!response.ok) {
    throw new Error("Failed to fetch metrics");
  }

  return response.json();
}

// Retrieve all servers
export async function fetchServers() {
  const response = await fetch(`${API_BASE_URL}/api/servers`);

  if (!response.ok) {
    throw new Error("Failed to fetch servers");
  }

  return response.json();
}

// aws server instances
export async function fetchAwsInstances() {
  const response = await fetch(
    `${API_BASE_URL}/api/aws/instances`
  );

  if (!response.ok) {
    throw new Error("Failed to fetch AWS instances");
  }

  return response.json();
}

// Add a new server
export async function addServer(server) {
  const response = await fetch(`${API_BASE_URL}/api/servers`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(server),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to add server");
  }

  return data;
}

// Delete a server
export async function deleteServer(serverId) {
  const response = await fetch(
    `${API_BASE_URL}/api/servers/${serverId}`,
    {
      method: "DELETE",
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to delete server");
  }

  return data;
}

