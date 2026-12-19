import { useCallback, useEffect, useRef, useState } from "react";

const narration = [
  "Beyond the destination, there is a feeling waiting to be discovered.",
  "A quiet morning beside the water. The open road stretching into somewhere new. The warmth of a place whose stories stay with you.",
  "Travel is more than where you go. It is the people you meet, the cultures you discover, and the memories you make along the way.",
  "Whether you are travelling solo, sharing the journey with friends, or meeting new people on a group getaway, there is always more to experience.",
  "Discover beautiful places, connect with local experiences, and let every journey bring a fresh perspective.",
  "Your next story begins with a single journey.",
  "Travel through us."
].join(" ");

export default function VoiceOver() {
  const [supported, setSupported] = useState(false);
  const [status, setStatus] = useState<"loading" | "playing" | "paused" | "blocked" | "ended">("loading");
  const started = useRef(false);

  const speak = useCallback(() => {
    if (!(typeof window !== "undefined" && "speechSynthesis" in window)) {
      setStatus("blocked");
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(narration);
    const voices = window.speechSynthesis.getVoices();
    const preferred = voices.find((voice) => /en-ZA/i.test(voice.lang))
      || voices.find((voice) => /en-GB/i.test(voice.lang))
      || voices.find((voice) => /^en/i.test(voice.lang));
    if (preferred) utterance.voice = preferred;
    utterance.lang = preferred?.lang || "en-ZA";
    utterance.rate = 0.82;
    utterance.pitch = 0.88;
    utterance.volume = 1;
    utterance.onstart = () => setStatus("playing");
    utterance.onend = () => setStatus("ended");
    utterance.onerror = (event) => setStatus(event.error === "canceled" ? "paused" : "blocked");
    started.current = true;
    window.speechSynthesis.speak(utterance);
    window.setTimeout(() => {
      if (window.speechSynthesis.speaking) setStatus("playing");
      else if (status !== "ended") setStatus("blocked");
    }, 900);
  }, [status]);

  useEffect(() => {
    const available = typeof window !== "undefined" && "speechSynthesis" in window;
    setSupported(available);
    if (!available) {
      setStatus("blocked");
      return;
    }
    const attempt = () => {
      if (started.current) return;
      started.current = true;
      const utterance = new SpeechSynthesisUtterance(narration);
      const voices = window.speechSynthesis.getVoices();
      const preferred = voices.find((voice) => /en-ZA/i.test(voice.lang))
        || voices.find((voice) => /en-GB/i.test(voice.lang))
        || voices.find((voice) => /^en/i.test(voice.lang));
      if (preferred) utterance.voice = preferred;
      utterance.lang = preferred?.lang || "en-ZA";
      utterance.rate = 0.82;
      utterance.pitch = 0.88;
      utterance.volume = 1;
      utterance.onstart = () => setStatus("playing");
      utterance.onend = () => setStatus("ended");
      utterance.onerror = () => setStatus("blocked");
      window.speechSynthesis.speak(utterance);
      window.setTimeout(() => {
        if (window.speechSynthesis.speaking) setStatus("playing");
        else setStatus("blocked");
      }, 1100);
    };
    const timer = window.setTimeout(attempt, 700);
    return () => {
      window.clearTimeout(timer);
      window.speechSynthesis.cancel();
    };
  }, []);

  const pause = () => {
    window.speechSynthesis.pause();
    setStatus("paused");
  };
  const resume = () => {
    if (status === "paused") {
      window.speechSynthesis.resume();
      setStatus("playing");
    } else speak();
  };

  if (!supported) return null;
  return (
    <aside className="voice-over-control" aria-label="Landing page narration">
      <span className="voice-over-label">THE XGETAWAYSX STORY</span>
      <div className="voice-over-actions">
        {status === "playing" ? (
          <button type="button" onClick={pause} aria-label="Pause narration">Ⅱ Pause voice</button>
        ) : (
          <button type="button" onClick={resume} aria-label={status === "paused" ? "Resume narration" : "Enable narration"}>
            {status === "paused" ? "▶ Resume voice" : status === "blocked" ? "▶ Enable sound" : status === "ended" ? "↻ Replay story" : "▶ Play voice"}
          </button>
        )}
        {status !== "ended" && status !== "blocked" && (
          <button type="button" className="voice-over-stop" onClick={() => { window.speechSynthesis.cancel(); setStatus("paused"); }} aria-label="Stop narration">Stop</button>
        )}
      </div>
      <span className="voice-over-status" aria-live="polite">
        {status === "playing" ? "Narration playing" : status === "paused" ? "Narration paused" : status === "ended" ? "Story complete" : status === "blocked" ? "Tap to hear the story" : "Preparing the story"}
      </span>
    </aside>
  );
}
