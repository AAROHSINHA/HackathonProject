export type Mode = "chat" | "dropdown";

export type Answer =
  | { type: "count"; count: number }
  | { type: "message"; text: string };

export interface Turn {
  id: string;
  question: string;
  /** Null while the answer is on its way. */
  answer: Answer | null;
}

export interface Chat {
  id: string;
  title: string;
  turns: Turn[];
}
