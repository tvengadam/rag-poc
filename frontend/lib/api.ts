const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type UploadedDocument = {
  document_id: string;
  filename: string;
  chunks: number;
};

export type ChatEvent =
  | { type: "token"; value: string }
  | { type: "sources"; value: number[] }
  | { type: "error"; value: string };

async function errorMessage(response: Response): Promise<string> {
  const body = await response.json().catch(() => null);
  return typeof body?.detail === "string" ? body.detail : "Request failed";
}

export async function uploadDocument(file: File): Promise<UploadedDocument> {
  const form = new FormData();
  form.append("file", file);

  const response = await fetch(`${API_URL}/api/upload`, { method: "POST", body: form });
  if (!response.ok) throw new Error(await errorMessage(response));

  return response.json();
}

export async function askQuestion(
  documentId: string,
  question: string,
  onEvent: (event: ChatEvent) => void,
): Promise<void> {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ document_id: documentId, question }),
  });
  if (!response.ok || !response.body) throw new Error(await errorMessage(response));

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += value;
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";

    lines.filter(Boolean).forEach((line) => onEvent(JSON.parse(line)));
  }
}
