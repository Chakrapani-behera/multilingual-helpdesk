"use client";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api";

import type {
  ModelEndpointUpdate,
  ModelEndpointResponse,
  ModelConnectionTestResponse,
  AIProvider,
} from "@/types/model-settings";

const PROVIDERS: {
  value: AIProvider;
  label: string;
  baseUrl: string;
}[] = [
  {
    value: "groq",
    label: "Groq",
    baseUrl: "https://api.groq.com/openai/v1",
  },
  {
    value: "openrouter",
    label: "OpenRouter",
    baseUrl: "https://openrouter.ai/api/v1",
  },
  {
    value: "nvidia_nim",
    label: "NVIDIA NIM",
    baseUrl: "https://integrate.api.nvidia.com/v1",
  },
];

export default function ModelSettingsPage() {
  const [provider, setProvider] = useState<AIProvider>("groq");
  const [originalProvider, setOriginalProvider] =
    useState<AIProvider>("groq");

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

  const needsNewApiKey =
    !configured || provider !== originalProvider;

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

      const savedProvider = data.provider as AIProvider;

      setProvider(savedProvider);
      setOriginalProvider(savedProvider);
      setModelName(data.model_name);
      setBaseUrl(data.base_url ?? "");
      setConfigured(data.api_key_configured);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Failed to load model settings.";

      if (message.includes("Model settings not configured")) {
        setConfigured(false);
      } else {
        setError(message);
      }
    } finally {
      setLoading(false);
    }
  }

  function handleProviderChange(value: AIProvider) {
    setProvider(value);

    const selectedProvider = PROVIDERS.find(
      (item) => item.value === value
    );

    if (selectedProvider) {
      setBaseUrl(selectedProvider.baseUrl);
    }

    // Avoid accidentally using a key entered for another provider.
    setApiKey("");

    setError("");
    setSuccess("");
    setTestResult("");
  }

  async function handleSave(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();

    try {
      setSaving(true);
      setError("");
      setSuccess("");
      setTestResult("");

      const payload: ModelEndpointUpdate = {
        provider,
        model_name: modelName.trim(),
        base_url: baseUrl.trim() || null,
      };

      if (apiKey.trim()) {
        payload.api_key = apiKey.trim();
      }

      if (needsNewApiKey && !payload.api_key) {
        setError(
          "A new API key is required when configuring or switching providers."
        );
        return;
      }

      const data = await apiRequest<ModelEndpointResponse>(
        "/api/admin/model-settings/",
        {
          method: "PUT",
          body: JSON.stringify(payload),
        }
      );

      const savedProvider = data.provider as AIProvider;

      setConfigured(data.api_key_configured);
      setProvider(savedProvider);
      setOriginalProvider(savedProvider);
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
    <div className="min-h-screen bg-slate-100 p-4 sm:p-6">
      <div className="mx-auto max-w-4xl">
        <div className="mb-6">
          <h1 className="text-xl font-bold text-slate-800 sm:text-2xl">
            AI Model Settings
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Configure the LLM provider used for ticket classification
            and reply generation.
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-6">
          <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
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
                AI Provider
              </label>

              <select
                value={provider}
                onChange={(e) =>
                  handleProviderChange(e.target.value as AIProvider)
                }
                required
                className={inputClass}
              >
                {PROVIDERS.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>

              <p className="mt-1 text-xs text-slate-500">
                Select the AI provider you want to use.
              </p>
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
                placeholder="Enter the model identifier from your provider"
              />

              <p className="mt-1 text-xs text-slate-500">
                Enter a model identifier supported by the selected provider.
              </p>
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
                placeholder="Provider API endpoint"
              />

              <p className="mt-1 text-xs text-slate-500">
                Automatically populated when you select a provider.
                Change only if you use a custom endpoint.
              </p>
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium text-slate-700">
                API Key
                {needsNewApiKey && (
                  <span className="ml-1 text-red-500">*</span>
                )}
              </label>

              <input
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                minLength={10}
                required={needsNewApiKey}
                autoComplete="new-password"
                className={inputClass}
                placeholder={
                  needsNewApiKey
                    ? "Enter your API key for this provider"
                    : "Enter a new key only if you want to replace it"
                }
              />

              {!needsNewApiKey && (
                <p className="mt-1 text-xs text-green-600">
                  An API key is already configured. Leave this field
                  empty to keep the existing key.
                </p>
              )}

              {provider !== originalProvider && (
                <p className="mt-1 text-xs text-amber-600">
                  Switching providers requires a new API key.
                </p>
              )}

              <p className="mt-1 text-xs text-slate-500">
                Your API key is stored encrypted by the backend.
              </p>
            </div>

            {error && (
              <div className="rounded-lg bg-red-50 p-3 text-sm text-red-600 break-words">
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

            <div className="flex flex-col gap-3 pt-3 sm:flex-row sm:justify-end">
              <button
                type="button"
                onClick={handleTestConnection}
                disabled={
                  !configured ||
                  provider !== originalProvider ||
                  saving ||
                  testing
                }
                className="w-full rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
              >
                {testing ? "Testing..." : "Test Connection"}
              </button>

              <button
                type="submit"
                disabled={saving || testing}
                className="w-full rounded-lg bg-blue-600 px-5 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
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