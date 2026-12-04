document.getElementById("askForm").addEventListener(
  "submit", async function (event) {
    event.preventDefault();

    const question = document.getElementById("question").value.trim();
    const status = document.getElementById("status");
    const answer = document.getElementById("answer");

    if (!question) return;

    status.textContent = "● THINKING...";
    answer.textContent = "";

    try {
      const response = await fetch("/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question })
      });

      const raw = await response.text();
      console.log("HTTP:", response.status);
      console.log("Response:", raw);
      console.log("HTTP:", response.status, "URL:", response.url, "Response:", raw);

      if (!raw.trim()) {
        throw new Error("Server ne khaali jawab diya.");
      }

      let data;

      try {
        data = JSON.parse(raw);
      } catch {
        throw new Error(
          "Server se JSON nahi mila. HTTP status: " + response.status
        );
      }

      if (!response.ok) {
        throw new Error(data.error || "Server error");
      }

      answer.textContent = data.answer;
      status.textContent = "● SPEAKING";

      const speech = new SpeechSynthesisUtterance(data.answer);

      speech.onend = () => {
        status.textContent = "● SYSTEM READY";
      };

      speechSynthesis.speak(speech);

    } catch (error) {
      status.textContent = "● ERROR";
      answer.textContent = error.message;
    }
  }
);