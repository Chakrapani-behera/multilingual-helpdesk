"use client";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api";

import type { User } from "@/types/agent";

import CreateAgentForm from "@/components/agents/CreateAgentForm";
import EditAgentForm from "@/components/agents/EditAgentForm";

export default function AgentsPage() {
  const [agents, setAgents] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedAgent, setSelectedAgent] = useState<User | null>(null);

  useEffect(() => {
    fetchAgents();
  }, []);

  async function fetchAgents() {
    try {
      setLoading(true);
      setError("");

      const data = await apiRequest<User[]>("/api/users/");

      setAgents(data.filter((user) => user.role === "agent"));
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load agents."
      );
    } finally {
      setLoading(false);
    }
  }

  function handleAgentCreated(agent: User) {
    setAgents((previousAgents) => [agent, ...previousAgents]);
    setShowCreateForm(false);
  }

  function handleAgentUpdated(updatedAgent: User) {
    setAgents((previousAgents) =>
      previousAgents.map((agent) =>
        agent.id === updatedAgent.id ? updatedAgent : agent
      )
    );

    setSelectedAgent(null);
  }

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="mx-auto max-w-6xl">

        <div className="mb-6 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-800">
              Agent Management
            </h1>

            <p className="mt-1 text-sm text-slate-500">
              Create and manage support agents.
            </p>
          </div>

          <button
            onClick={() => {
              setShowCreateForm((previous) => !previous);
              setSelectedAgent(null);
            }}
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            {showCreateForm ? "Close Form" : "+ Create Agent"}
          </button>
        </div>

        {showCreateForm && (
          <div className="mb-6">
            <CreateAgentForm
              onCreated={handleAgentCreated}
              onCancel={() => setShowCreateForm(false)}
            />
          </div>
        )}

        {selectedAgent && (
          <div className="mb-6">
            <EditAgentForm
              agent={selectedAgent}
              onUpdated={handleAgentUpdated}
              onCancel={() => setSelectedAgent(null)}
            />
          </div>
        )}

        <div className="rounded-xl border border-slate-200 bg-white shadow-sm">

          <div className="border-b border-slate-200 px-6 py-4">
            <h2 className="font-semibold text-slate-800">
              All Agents ({agents.length})
            </h2>
          </div>

          {loading ? (
            <div className="p-8 text-center text-slate-500">
              Loading agents...
            </div>
          ) : error ? (
            <div className="p-8 text-center">
              <p className="text-sm text-red-600">{error}</p>

              <button
                onClick={fetchAgents}
                className="mt-3 text-sm font-medium text-blue-600 hover:underline"
              >
                Try again
              </button>
            </div>
          ) : agents.length === 0 ? (
            <div className="p-8 text-center text-slate-500">
              No agents found. Create your first agent.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">

                <thead className="bg-slate-50 text-slate-600">
                  <tr>
                    <th className="px-6 py-3 font-medium">Name</th>
                    <th className="px-6 py-3 font-medium">Email</th>
                    <th className="px-6 py-3 font-medium">Status</th>
                    <th className="px-6 py-3 font-medium">Actions</th>
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-100">
                  {agents.map((agent) => (
                    <tr key={agent.id} className="hover:bg-slate-50">

                      <td className="px-6 py-4 font-medium text-slate-800">
                        {agent.name}
                      </td>

                      <td className="px-6 py-4 text-slate-600">
                        {agent.email}
                      </td>

                      <td className="px-6 py-4">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-medium ${
                            agent.is_active
                              ? "bg-green-100 text-green-700"
                              : "bg-red-100 text-red-700"
                          }`}
                        >
                          {agent.is_active ? "Active" : "Inactive"}
                        </span>
                      </td>

                      <td className="px-6 py-4">
                        <button
                          onClick={() => {
                            setSelectedAgent(agent);
                            setShowCreateForm(false);
                          }}
                          className="font-medium text-blue-600 hover:text-blue-800"
                        >
                          Edit
                        </button>
                      </td>

                    </tr>
                  ))}
                </tbody>

              </table>
            </div>
          )}

        </div>
      </div>
    </div>
  );
}