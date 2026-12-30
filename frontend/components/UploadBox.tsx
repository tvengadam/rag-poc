"use client";

import { ChangeEvent, useState } from "react";
import { UploadedDocument, uploadDocument } from "@/lib/api";

type Props = {
  onUploaded: (document: UploadedDocument) => void;
};

export default function UploadBox({ onUploaded }: Props) {
  const [status, setStatus] = useState("Choose a PDF to start.");
  const [busy, setBusy] = useState(false);

  async function handleChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;

    setBusy(true);
    setStatus(`Processing ${file.name}...`);

    try {
      const document = await uploadDocument(file);
      onUploaded(document);
      setStatus(`${document.filename} is ready (${document.chunks} chunks).`);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card">
      <input type="file" accept="application/pdf" onChange={handleChange} disabled={busy} />
      <p className="muted">{status}</p>
    </section>
  );
}
