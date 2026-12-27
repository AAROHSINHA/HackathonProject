import type { Answer } from "../types";

// Stand-in until the backend and language model are connected.
// Replace the body with a request to the API; the signature can stay.
export async function ask(question: string): Promise<Answer> {
  void question;
  await new Promise((resolve) => setTimeout(resolve, 1400));
  return {
    type: "message",
    text: "The question service isn't connected yet, so there is no patient count to show.",
  };
}
