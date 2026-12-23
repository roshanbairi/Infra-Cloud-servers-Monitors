
import { useState, useEffect } from "react";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import MetricCard from "./components/MetricCard";
import ServerTable from "./components/ServerTable";

import {
  fetchMetrics,
  fetchServers,
  addServer,
  deleteServer,
  fetchAwsInstances
} from "./services/api";

import "./App.css";

function App() {
  const [metrics, setMetrics] = useState([]);
  const [servers, setServers] = useState([]);
  const [awsInstances, setAwsInstances] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    try {
      setError("");

      const [metricsData, serverData, awsData] =
        await Promise.all([
          fetchMetrics(),
          fetchServers(),
          fetchAwsInstances()
        ]);

      setMetrics([
        {
          id: 1,
          title: "CPU Usage",
          value: metricsData.cpu_usage,
          unit: "%",
        },
        {
          id: 2,
          title: "Memory Usage",
          value: metricsData.memory_usage,
          unit: "%",
        },
        {
          id: 3,
          title: "Disk Usage",
          value: metricsData.disk_usage,
          unit: "%",
        },
        {
          id: 4,
          title: "Active Servers",
          value: metricsData.active_servers,
          unit: "",
        },
      ]);

      setServers(serverData);
      setAwsInstances(awsData.instances);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  async function handleAddServer(server) {
    await addServer(server);
    await loadDashboard();
  }

  async function handleDeleteServer(serverId) {
    await deleteServer(serverId);
    await loadDashboard();
  }

  return (
    <div className="dashboard">
      <Sidebar />

      <main className="main-content">
        <Header />

        {loading && <p>Loading dashboard...</p>}

        {error && <p className="error-message">{error}</p>}

        {!loading && !error && (
          <>
            <section className="metrics-grid">
              {metrics.map((metric) => (
                <MetricCard key={metric.id} {...metric} />
              ))}
            </section>

            <ServerTable
              servers={servers}
              onAdd={handleAddServer}
              onDelete={handleDeleteServer}
            />

            <section className="aws-section">
              <h2>AWS Infrastructure</h2>

              <p>
                Total AWS Instances: {awsInstances.length}
              </p>

              <table>
                <thead>
                  <tr>
                    <th>Instance ID</th>
                    <th>Instance Type</th>
                    <th>Status</th>
                    <th>Availability Zone</th>
                  </tr>
                </thead>

                <tbody>
                  {awsInstances.map((instance) => (
                    <tr key={instance.instance_id}>
                      <td>{instance.instance_id}</td>
                      <td>{instance.instance_type}</td>
                      <td>{instance.state}</td>
                      <td>{instance.availability_zone}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
