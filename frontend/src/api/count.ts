import type { Answer, Filters, Options } from "../types";
import { request, toAnswer, type CountResult } from "./client";

export function getOptions(): Promise<Options> {
  return request<Options>("/options");
}

export function countPatients(filters: Filters): Promise<Answer> {
  return toAnswer(request<CountResult>("/count", filters));
}
