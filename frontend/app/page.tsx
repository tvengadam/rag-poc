"use client";

import { useState } from "react";
import ChatWindow from "@/components/ChatWindow";
import UploadBox from "@/components/UploadBox";
import { UploadedDocument } from "@/lib/api";

export default function Home() {
  const [document, setDocument] = useState<UploadedDocument | null>(null);

  return (
    <main>
      <h1>Chat with your document</h1>
      <UploadBox onUploaded={setDocument} />
      {document && <ChatWindow key={document.document_id} documentId={document.document_id} />}
    </main>
  );
}
