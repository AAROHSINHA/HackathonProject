import type { Answer } from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export interface CountResult {
  status: "ok" | "refused" | "unsupported";
  message: string;
  count: number | null;
  understood: string[];
}

/** Calls the backend. Throws an Error whose message can be shown to the user. */
export async function request<T>(path: string, body?: unknown): Promise<T> {
  console.log("[api]", path, body ?? "");
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method: body ? "POST" : "GET",
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
      signal: AbortSignal.timeout(60_000),
    });
  } catch (error) {
    console.error("[api] request failed:", error);
    throw new Error("We can't reach the service right now. Please try again in a moment.", { cause: error });
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    console.error("[api] server error:", response.status, data);
    // Rejected fields come back as a list, each with its own message.
    const detail = typeof data?.detail === "string" ? data.detail : data?.detail?.[0]?.msg;
    throw new Error(detail ?? "Something went wrong. Please try again.");
  }
  console.log("[api] result:", data);
  return data as T;
}

/** Turns a count request into something the screen can show, errors included. */
export async function toAnswer(pending: Promise<CountResult>): Promise<Answer> {
  try {
    const result = await pending;
    if (result.status === "ok" && result.count !== null) {
      return { type: "count", count: result.count, understood: result.understood };
    }
    return { type: "message", text: result.message, understood: result.understood };
  } catch (error) {
    return { type: "message", text: error instanceof Error ? error.message : "Something went wrong." };
  }
}
