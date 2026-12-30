"use client";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api";

import type {
  ModelEndpointUpdate,
  ModelEndpointResponse,
  ModelConnectionTestResponse,
} from "@/types/model-settings";

export default function ModelSettingsPage() {
  const [provider, setProvider] = useState("groq");
  const [modelName, setModelName] = useState("");
  const [baseUrl, setBaseUrl] = useState("");
  const [apiKey, setApiKey] = useState("");

  const [configured, setConfigured] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [testing, setTesting] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [testResult, setTestResult] = useState("");

  useEffect(() => {
    loadSettings();
  }, []);

  async function loadSettings() {
    try {
      setLoading(true);
      setError("");

      const data = await apiRequest<ModelEndpointResponse>(
        "/api/admin/model-settings/"
      );

      setProvider(data.provider);
      setModelName(data.model_name);
      setBaseUrl(data.base_url ?? "");
      setConfigured(data.api_key_configured);
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Failed to load model settings.";

      if (message.includes("Model settings not configured")) {
        setConfigured(false);
      } else {
        setError(message);
      }
    } finally {
      setLoading(false);
    }
  }

  async function handleSave(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();

    try {
      setSaving(true);
      setError("");
      setSuccess("");
      setTestResult("");

      const payload: ModelEndpointUpdate = {
        provider: provider.trim(),
        model_name: modelName.trim(),
        base_url: baseUrl.trim() || null,
      };

      if (apiKey.trim()) {
        payload.api_key = apiKey.trim();
      }

      if (!configured && !payload.api_key) {
        setError("API key is required for initial configuration.");
        return;
      }

      const data = await apiRequest<ModelEndpointResponse>(
        "/api/admin/model-settings/",
        {
          method: "PUT",
          body: JSON.stringify(payload),
        }
      );

      setConfigured(data.api_key_configured);
      setProvider(data.provider);
      setModelName(data.model_name);
      setBaseUrl(data.base_url ?? "");
      setApiKey("");

      setSuccess("Model settings saved successfully.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Failed to save model settings."
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleTestConnection() {
    try {
      setTesting(true);
      setError("");
      setSuccess("");
      setTestResult("");

      const data = await apiRequest<ModelConnectionTestResponse>(
        "/api/admin/model-settings/test",
        {
          method: "POST",
        }
      );

      setTestResult(
        `${data.message}. Connected model: ${data.model}`
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Model connection failed."
      );
    } finally {
      setTesting(false);
    }
  }

  const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100";

  if (loading) {
    return (
      <div className="p-8 text-center text-slate-500">
        Loading model settings...
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="mx-auto max-w-4xl">

        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-800">
            AI Model Settings
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Configure the LLM provider used for ticket classification
            and reply generation.
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

          <div className="mb-6 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-800">
              Model Configuration
            </h2>

            <span
              className={`rounded-full px-3 py-1 text-xs font-medium ${
                configured
                  ? "bg-green-100 text-green-700"
                  : "bg-yellow-100 text-yellow-700"
              }`}
            >
              {configured ? "Configured" : "Not Configured"}
            </span>
          </div>

          <form onSubmit={handleSave} className="space-y-5">

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Provider
              </label>

              <input
                type="text"
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                minLength={2}
                maxLength={50}
                required
                className={inputClass}
                placeholder="groq"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Model Name
              </label>

              <input
                type="text"
                value={modelName}
                onChange={(e) => setModelName(e.target.value)}
                minLength={2}
                maxLength={100}
                required
                className={inputClass}
                placeholder="Enter model name"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                Base URL
                <span className="ml-1 text-slate-400">(Optional)</span>
              </label>

              <input
                type="url"
                value={baseUrl}
                onChange={(e) => setBaseUrl(e.target.value)}
                maxLength={500}
                className={inputClass}
                placeholder="https://api.groq.com/openai/v1"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                API Key
                {!configured && (
                  <span className="ml-1 text-red-500">*</span>
                )}
              </label>

              <input
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                minLength={10}
                required={!configured}
                className={inputClass}
                placeholder={
                  configured
                    ? "Enter a new key only if you want to replace it"
                    : "Enter your API key"
                }
              />

              {configured && (
                <p className="mt-1 text-xs text-green-600">
                  An API key is already configured. Leave this field
                  empty to keep the existing key.
                </p>
              )}
            </div>

            {error && (
              <div className="rounded-lg bg-red-50 p-3 text-sm text-red-600">
                {error}
              </div>
            )}

            {success && (
              <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
                {success}
              </div>
            )}

            {testResult && (
              <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
                {testResult}
              </div>
            )}

            <div className="flex flex-wrap justify-end gap-3 pt-3">

              <button
                type="button"
                onClick={handleTestConnection}
                disabled={!configured || saving || testing}
                className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {testing ? "Testing..." : "Test Connection"}
              </button>

              <button
                type="submit"
                disabled={saving || testing}
                className="rounded-lg bg-blue-600 px-5 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save Settings"}
              </button>

            </div>
          </form>
        </div>
      </div>
    </div>
  );
}