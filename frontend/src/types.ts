export type Mode = "chat" | "dropdown";

/** `understood` lists, in words, what the server actually counted. */
export type Answer =
  | { type: "count"; count: number; understood: string[] }
  | { type: "message"; text: string; understood?: string[] };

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

export interface Option {
  value: string;
  label: string;
}

export interface Options {
  conditions: Option[];
  drugs: Option[];
  labs: Option[];
}

/** The body of a count request. Fields that are left out are not filtered on. */
export interface Filters {
  condition?: string;
  drug?: string;
  lab?: string;
  above?: number;
  below?: number;
  min_age?: number;
  max_age?: number;
  after_first_drug?: boolean;
}
