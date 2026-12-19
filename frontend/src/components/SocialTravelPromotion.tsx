import { useEffect, useState } from "react";
import { ArrowRight, Compass, HeartHandshake, UsersRound } from "lucide-react";
import "./social-travel-promotion.css";

const slides = [
  {
    eyebrow: "TRAVEL TOGETHER",
    title: "You don't need a travel group to go.",
    copy: "Join an organised XGetawaySX experience and meet people who are just as curious about the world as you are.",
    image: "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=1800&q=85",
    action: "Explore group getaways",
    href: "/trips/#find-your-circle",
    icon: UsersRound,
  },
  {
    eyebrow: "NEW PLACES. NEW PERSPECTIVES.",
    title: "Arrive as strangers. Leave with stories.",
    copy: "Share a road, a meal, a trail or a cultural experience with people you might never otherwise have met.",
    image: "https://images.unsplash.com/photo-1511632765486-a01980e01a18?auto=format&fit=crop&w=1800&q=85",
    action: "Discover the experience",
    href: "/about/",
    icon: HeartHandshake,
  },
  {
    eyebrow: "YOUR NEXT CIRCLE STARTS HERE",
    title: "Make room for new connections.",
    copy: "Whether you travel solo or simply want to widen your circle, our organised group journeys are designed to bring people together.",
    image: "https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=1800&q=85",
    action: "Create your travel account",
    href: "/account/",
    icon: Compass,
  },
];

export default function SocialTravelPromotion() {
  const [active, setActive] = useState(0);
  const [paused, setPaused] = useState(false);
  const current = slides[active];

  useEffect(() => {
    if (paused || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = window.setInterval(() => setActive(value => (value + 1) % slides.length), 7000);
    return () => window.clearInterval(timer);
  }, [paused]);

  const Icon = current.icon;
  return (
    <section
      className="social-travel-promo"
      aria-label="Organised social travel experiences"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setPaused(false); }}
    >
      <div className="social-travel-promo-image" style={{ backgroundImage: `url("${current.image}")` }} aria-hidden="true" />
      <div className="social-travel-promo-shade" aria-hidden="true" />
      <div className="social-travel-promo-content" aria-live="polite">
        <p className="social-travel-promo-eyebrow"><Icon size={15}/> {current.eyebrow}</p>
        <h2>{current.title}</h2>
        <p>{current.copy}</p>
        <a className="social-travel-promo-cta" href={current.href}>{current.action} <ArrowRight size={17}/></a>
      </div>
      <div className="social-travel-promo-controls" aria-label="Social travel promotions">
        <div className="social-travel-promo-dots">
          {slides.map((slide, index) => (
            <button key={slide.eyebrow} type="button" className={index === active ? "is-active" : ""} aria-label={`Show promotion ${index + 1}: ${slide.eyebrow}`} aria-pressed={index === active} onClick={() => setActive(index)} />
          ))}
        </div>
        <button type="button" className="social-travel-promo-pause" onClick={() => setPaused(value => !value)} aria-label={paused ? "Resume promotions" : "Pause promotions"}>{paused ? "PLAY" : "PAUSE"}</button>
      </div>
      <span className="social-travel-promo-foot">XGETAWAYSX · TRAVEL THROUGH US.</span>
    </section>
  );
}
