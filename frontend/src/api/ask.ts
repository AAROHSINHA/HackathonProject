import type { Answer } from "../types";
import { request, toAnswer, type CountResult } from "./client";

export function ask(question: string): Promise<Answer> {
  return toAnswer(request<CountResult>("/ask", { question }));
}
