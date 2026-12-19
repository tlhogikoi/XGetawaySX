import { useEffect, useRef, useState } from "react";
import { Volume2, VolumeX, Pause, Play } from "lucide-react";
import "./voice-over.css";

// This is the exact approved 63.1-second Themba WAV take.
// Its voice, pacing and pronunciation are already baked into the recording.
const APPROVED_NARRATION =
  "https://resource2.heygen.ai/text_to_speech/35fe7f979ea442df8ad60f646cb3cf90/5b80f77e671848498b1bf2ab28bfacf8/id=3f9ae3bd5792412399d98d97afc945df.wav";

export default function VoiceOver() {
  const audioRef = useRef<HTMLAudioElement>(null);
  const autoplayAttempted = useRef(false);
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(false);
  const [needsGesture, setNeedsGesture] = useState(false);
  const [unavailable, setUnavailable] = useState(false);
  const [volume, setVolume] = useState(1);
  const [position, setPosition] = useState<{ x: number; y: number } | null>(null);
  const dragOffset = useRef({ x: 0, y: 0 });
  const dragging = useRef(false);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem("xgetawaysx-voiceover-position");
      if (saved) {
        const parsed = JSON.parse(saved) as { x?: number; y?: number };
        if (typeof parsed.x === "number" && typeof parsed.y === "number") {
          setPosition({
            x: Math.max(8, Math.min(parsed.x, window.innerWidth - 80)),
            y: Math.max(8, Math.min(parsed.y, window.innerHeight - 80)),
          });
        }
      }
    } catch {
      // Ignore unavailable storage or invalid saved coordinates.
    }
  }, []);

  useEffect(() => {
    if (!position) return;
    try {
      window.localStorage.setItem("xgetawaysx-voiceover-position", JSON.stringify(position));
    } catch {
      // The control remains movable even when storage is unavailable.
    }
  }, [position]);

  const startDrag = (event: React.PointerEvent<HTMLDivElement>) => {
    if (event.button !== 0 && event.pointerType === "mouse") return;
    const panel = event.currentTarget.parentElement;
    if (!panel) return;
    const rect = panel.getBoundingClientRect();
    dragOffset.current = { x: event.clientX - rect.left, y: event.clientY - rect.top };
    dragging.current = true;
    setPosition({ x: rect.left, y: rect.top });
    event.currentTarget.setPointerCapture(event.pointerId);
    event.preventDefault();
  };

  const moveDrag = (event: React.PointerEvent<HTMLDivElement>) => {
    if (!dragging.current) return;
    const panel = event.currentTarget.parentElement;
    if (!panel) return;
    const maxX = Math.max(8, window.innerWidth - panel.offsetWidth - 8);
    const maxY = Math.max(8, window.innerHeight - panel.offsetHeight - 8);
    setPosition({
      x: Math.max(8, Math.min(event.clientX - dragOffset.current.x, maxX)),
      y: Math.max(8, Math.min(event.clientY - dragOffset.current.y, maxY)),
    });
  };

  const stopDrag = () => { dragging.current = false; };

  const playNarration = async () => {
    const audio = audioRef.current;
    if (!audio) return;
    try {
      audio.muted = false;
      audio.volume = volume;
      if (audio.ended) audio.currentTime = 0;
      await audio.play();
      setPlaying(true);
      setMuted(false);
      setNeedsGesture(false);
      setUnavailable(false);
    } catch {
      setPlaying(false);
      setNeedsGesture(true);
    }
  };

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    const onEnded = () => setPlaying(false);
    const onError = () => {
      setPlaying(false);
      setUnavailable(true);
      setNeedsGesture(false);
    };
    audio.addEventListener("ended", onEnded);
    audio.addEventListener("error", onError);

    // Attempt autoplay on page load. Browsers may require a user gesture.
    const timer = window.setTimeout(() => {
      if (autoplayAttempted.current) return;
      autoplayAttempted.current = true;
      audio.volume = 1;
      audio.muted = false;
      audio.play()
        .then(() => {
          setPlaying(true);
          setNeedsGesture(false);
        })
        .catch(() => {
          setPlaying(false);
          setNeedsGesture(true);
        });
    }, 700);

    return () => {
      window.clearTimeout(timer);
      audio.pause();
      audio.removeEventListener("ended", onEnded);
      audio.removeEventListener("error", onError);
    };
  }, []);

  const togglePlayback = async () => {
    const audio = audioRef.current;
    if (!audio) return;
    if (audio.paused) {
      await playNarration();
    } else {
      audio.pause();
      setPlaying(false);
    }
  };

  const toggleMute = () => {
    const audio = audioRef.current;
    if (!audio) return;
    const nextMuted = !muted;
    audio.muted = nextMuted;
    setMuted(nextMuted);
    if (!nextMuted && audio.paused) void playNarration();
  };

  const changeVolume = (nextVolume: number) => {
    setVolume(nextVolume);
    if (audioRef.current) {
      audioRef.current.volume = nextVolume;
      if (nextVolume > 0 && muted) {
        audioRef.current.muted = false;
        setMuted(false);
      }
    }
  };

  return (
    <aside
      className={`voice-over-control${position ? " voice-over-positioned" : ""}`}
      aria-label="Landing page narration"
      style={position ? { left: position.x, top: position.y, right: "auto" } : undefined}
    >
      <audio ref={audioRef} src={APPROVED_NARRATION} preload="auto" playsInline />
      <div\n        className="voice-over-drag-handle"\n        onPointerDown={startDrag}\n        onPointerMove={moveDrag}\n        onPointerUp={stopDrag}\n        onPointerCancel={stopDrag}\n        title="Drag to move these controls"\n        aria-label="Drag to move narration controls"\n      >\n        <span className="voice-over-label">BEYOND THE DESTINATION</span>\n        <span className="voice-over-move-hint" aria-hidden="true">⠿ MOVE</span>\n      </div>
      {needsGesture && !unavailable && (
        <p className="voice-over-prompt">Tap to hear the journey.</p>
      )}
      {unavailable && (
        <p className="voice-over-prompt" role="status">The narration could not load. Please try again.</p>
      )}
      <div className="voice-over-actions">
        <button type="button" onClick={() => void togglePlayback()} aria-label={playing ? "Pause narration" : "Play narration"}>
          {playing ? <Pause size={16} /> : <Play size={16} />}
          <span>{playing ? "Pause" : unavailable ? "Try again" : needsGesture ? "Enable sound" : "Play narration"}</span>
        </button>
        <button type="button" className="voice-over-mute" onClick={toggleMute} aria-label={muted ? "Unmute narration" : "Mute narration"}>
          {muted ? <VolumeX size={16} /> : <Volume2 size={16} />}
          <span>{muted ? "Muted" : "Sound on"}</span>
        </button>
      </div>
      <label className="voice-over-volume">
        <span>Volume</span>
        <input
          type="range"
          min="0"
          max="1"
          step="0.05"
          value={volume}
          onChange={(event) => changeVolume(Number(event.target.value))}
          aria-label="Narration volume"
        />
      </label>
    </aside>
  );
}
