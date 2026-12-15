import { useEffect, useRef, useState } from "react";
import { Volume2, VolumeX, Pause, Play } from "lucide-react";
import "./voiceover-fallback.css";

type Props = {
  narrationSrc?: string;
  musicSrc?: string;
};

export default function VoiceoverFallback({
  narrationSrc = "https://resource2.heygen.ai/text_to_speech/35fe7f979ea442df8ad60f646cb3cf90/5b80f77e671848498b1bf2ab28bfacf8/id=3f9ae3bd5792412399d98d97afc945df.wav",
  musicSrc = "",
}: Props) {
  const narrationRef = useRef<HTMLAudioElement>(null);
  const musicRef = useRef<HTMLAudioElement>(null);
  const [needsGesture, setNeedsGesture] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(false);
  const [unavailable, setUnavailable] = useState(false);

  const startAudio = async () => {
    const narration = narrationRef.current;
    if (!narration) return;
    try {
      narration.muted = false;
      narration.volume = 1;
      await narration.play();
      if (musicRef.current) {
        musicRef.current.volume = 0.18;
        musicRef.current.muted = false;
        void musicRef.current.play().catch(() => undefined);
      }
      setNeedsGesture(false);
      setUnavailable(false);
      setPlaying(true);
      setMuted(false);
    } catch {
      setNeedsGesture(true);
      setPlaying(false);
      setUnavailable(true);
    }
  };

  useEffect(() => {
    const narration = narrationRef.current;
    if (!narration) return;
    narration.volume = 1;
    narration.muted = false;
    narration.play()
      .then(() => {
        setPlaying(true);
        setNeedsGesture(false);
        if (musicRef.current) {
          musicRef.current.volume = 0.18;
          void musicRef.current.play().catch(() => undefined);
        }
      })
      .catch(() => {
        setNeedsGesture(true);
        setPlaying(false);
      });

    const onEnded = () => setPlaying(false);
    const onError = () => {
      setNeedsGesture(true);
      setUnavailable(true);
      setPlaying(false);
    };
    narration.addEventListener("ended", onEnded);
    narration.addEventListener("error", onError);
    return () => {
      narration.removeEventListener("ended", onEnded);
      narration.removeEventListener("error", onError);
      narration.pause();
      musicRef.current?.pause();
    };
  }, [narrationSrc, musicSrc]);

  const togglePlayback = async () => {
    const narration = narrationRef.current;
    if (!narration) return;
    if (narration.paused) {
      if (narration.ended) narration.currentTime = 0;
      await startAudio();
    } else {
      narration.pause();
      musicRef.current?.pause();
      setPlaying(false);
    }
  };

  const toggleMute = () => {
    const next = !muted;
    setMuted(next);
    if (narrationRef.current) narrationRef.current.muted = next;
    if (musicRef.current) musicRef.current.muted = next;
    if (next) {
      setNeedsGesture(false);
    } else if (narrationRef.current?.paused) {
      void startAudio();
    }
  };

  return (
    <div className="voiceover-experience" aria-live="polite">
      <audio ref={narrationRef} src={narrationSrc} preload="auto" playsInline />
      {musicSrc && <audio ref={musicRef} src={musicSrc} preload="none" loop playsInline />}
      {needsGesture && !unavailable && (
        <div className="voiceover-enable">
          <span className="voiceover-enable-copy">Take in the journey with sound.</span>
          <button type="button" onClick={() => void startAudio()}>
            <Volume2 size={16} /> Enable sound
          </button>
        </div>
      )}
      {unavailable && (
        <div className="voiceover-enable">
          <span className="voiceover-enable-copy">The audio experience is not available right now.</span>
          <button type="button" onClick={() => void startAudio()}>
            <Play size={15} /> Try again
          </button>
        </div>
      )}
      <div className="voiceover-controls" aria-label="Voice-over controls">
        <button type="button" onClick={() => void togglePlayback()} aria-label={playing ? "Pause narration" : "Play narration"} title={playing ? "Pause narration" : "Play narration"}>
          {playing ? <Pause size={16} /> : <Play size={16} />}
          <span>{playing ? "Pause" : "Play narration"}</span>
        </button>
        <button type="button" onClick={toggleMute} aria-label={muted ? "Unmute narration" : "Mute narration"} title={muted ? "Unmute" : "Mute"}>
          {muted ? <VolumeX size={16} /> : <Volume2 size={16} />}
          <span>{muted ? "Sound off" : "Sound on"}</span>
        </button>
      </div>
    </div>
  );
}
