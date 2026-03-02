import React, { useState } from "react";

const PDFUploader: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [message, setMessage] = useState<string>("");
  const [question, setQuestion] = useState<string>("");
  const [answer, setAnswer] = useState<string>("");
  const [uploading, setUploading] = useState<boolean>(false);
  const [querying, setQuerying] = useState<boolean>(false);

  // -------- File Upload --------
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setMessage("");
      setAnswer("");
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setMessage("Please select a PDF first.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setUploading(true);
    try {
      const response = await fetch("http://localhost:8000/upload", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      setMessage(data.message || "Upload successful!");
    } catch (error) {
      console.error(error);
      setMessage("Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  // -------- Query PDF --------
  const handleQuery = async () => {
    if (!question.trim()) {
      setAnswer("Please enter a question.");
      return;
    }

    setQuerying(true);
    try {
      const response = await fetch("http://localhost:8000/query", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
      });

      const data = await response.json();
      setAnswer(data.answer || "No answer returned.");
    } catch (error) {
      console.error(error);
      setAnswer("Query failed.");
    } finally {
      setQuerying(false);
    }
  };

  return (
    <div style={styles.container}>
      <h2>Mortgage PDF Evaluator</h2>

      {/* Upload Section */}
      <div style={styles.section}>
        <h3>Upload PDF</h3>
        <input type="file" accept="application/pdf" onChange={handleFileChange} />
        <button onClick={handleUpload} style={styles.button} disabled={uploading}>
          {uploading ? "Uploading..." : "Upload"}
        </button>
        {message && <p>{message}</p>}
      </div>

      {/* Query Section */}
      <div style={styles.section}>
        <h3>Ask a Question</h3>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          style={styles.input}
          placeholder="Enter your question about the PDF..."
        />
        <button onClick={handleQuery} style={styles.button} disabled={querying}>
          {querying ? "Asking..." : "Ask"}
        </button>
        {answer && <p><strong>Answer:</strong> {answer}</p>}
      </div>
    </div>
  );
};

const styles = {
  container: {
    padding: "2rem",
    textAlign: "center" as const,
  },
  section: {
    marginBottom: "2rem",
  },
  button: {
    marginTop: "1rem",
    padding: "0.5rem 1rem",
    cursor: "pointer",
  },
  input: {
    width: "60%",
    padding: "0.5rem",
    marginTop: "0.5rem",
  },
};

export default PDFUploader;
