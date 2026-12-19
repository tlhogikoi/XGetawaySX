import { useEffect, useMemo, useState } from "react";
import { ArrowRight, CalendarDays, MapPin, UsersRound, UserRoundPlus, X } from "lucide-react";
import "./group-trips.css";

type Trip = {
  id: number; title: string; slug: string; tagline: string; description: string;
  destination: string; province: string; country: string; start_date: string; end_date: string;
  meeting_point: string; image_url: string; price_per_person: string; currency: string;
  capacity: number; minimum_group_size: number; registration_deadline: string | null;
  registration_open: boolean; travellers_joined: number; spaces_remaining: number;
};
type Registration = {
  id: number; trip: Trip; party_size: number; introduction: string;
  interests: string; status: "requested" | "confirmed" | "cancelled";
  created_at: string;
};

const API = (import.meta as ImportMeta & { env: Record<string, string | undefined> }).env.VITE_API_BASE_URL ?? "";
const dateLabel = (value: string) => new Date(`${value}T12:00:00`).toLocaleDateString("en-ZA", { day: "numeric", month: "short", year: "numeric" });
const money = (amount: string, currency: string) => new Intl.NumberFormat("en-ZA", { style: "currency", currency }).format(Number(amount));

export default function GroupTrips({ mode = "discover", accessToken: suppliedToken }: { mode?: "discover" | "my"; accessToken?: string }) {
  const [trips, setTrips] = useState<Trip[]>([]);
  const [registrations, setRegistrations] = useState<Registration[]>([]);
  const [token, setToken] = useState(suppliedToken ?? "");
  const [selected, setSelected] = useState<Trip | null>(null);
  const [partySize, setPartySize] = useState(1);
  const [introduction, setIntroduction] = useState("");
  const [interests, setInterests] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const headers = useMemo(() => ({
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  }), [token]);

  async function load() {
    const response = await fetch(`${API}/api/v1/partners/${mode === "my" ? "organised-trips/registrations/" : "organised-trips/"}`, {
      headers: mode === "my" ? headers : {},
    });
    if (!response.ok) throw new Error(response.status === 401 ? "Please sign in again to view your trip registrations." : "We couldn't load organised trips right now.");
    const data = await response.json();
    if (mode === "my") setRegistrations(data as Registration[]);
    else setTrips(data as Trip[]);
  }

  useEffect(() => {
    const activeToken = suppliedToken || sessionStorage.getItem("xgs_access") || "";
    setToken(activeToken);
    let active = true;
    const run = async () => {
      try {
        const response = await fetch(`${API}/api/v1/partners/${mode === "my" ? "organised-trips/registrations/" : "organised-trips/"}`, {
          headers: mode === "my" && activeToken ? { Authorization: `Bearer ${activeToken}` } : {},
        });
        if (!response.ok) throw new Error(response.status === 401 ? "Please sign in again to view your trip registrations." : "We couldn't load organised trips right now.");
        const data = await response.json();
        if (!active) return;
        if (mode === "my") setRegistrations(data as Registration[]);
        else setTrips(data as Trip[]);
      } catch (reason) {
        if (active) setError(reason instanceof Error ? reason.message : "Unable to load trips.");
      }
    };
    run();
    return () => { active = false; };
  }, [mode, suppliedToken]);

  async function register() {
    if (!selected) return;
    if (!token) { window.location.href = "/account/"; return; }
    setBusy(true); setError(""); setNotice("");
    try {
      const response = await fetch(`${API}/api/v1/partners/organised-trips/registrations/`, {
        method: "POST", headers,
        body: JSON.stringify({ trip_id: selected.id, party_size: partySize, introduction, interests }),
      });
      const data = await response.json();
      if (!response.ok) {
        const detail = data.detail || Object.values(data).flat().join(" ");
        throw new Error(detail || "We couldn't submit your registration.");
      }
      setNotice("Your registration request has been received. We'll keep your place request linked to your account.");
      setSelected(null); setIntroduction(""); setInterests(""); setPartySize(1);
      await load();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Registration failed. Please try again.");
    } finally { setBusy(false); }
  }

  async function cancel(registrationId: number) {
    if (!window.confirm("Cancel your registration request for this trip?")) return;
    setBusy(true); setError(""); setNotice("");
    try {
      const response = await fetch(`${API}/api/v1/partners/organised-trips/registrations/${registrationId}/`, { method: "DELETE", headers });
      if (!response.ok) throw new Error("We couldn't cancel this registration.");
      setNotice("Your registration has been cancelled.");
      await load();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Cancellation failed.");
    } finally { setBusy(false); }
  }

  if (mode === "my") return (
    <section className="group-trips group-trips-account">
      <div className="group-trips-heading"><div><p className="eyebrow">YOUR TRAVEL CIRCLE</p><h2>My group trips</h2><p>Track your registration requests and confirmed group departures.</p></div><UsersRound size={25}/></div>
      {error && <p className="group-trips-feedback is-error" role="alert">{error}</p>}
      {notice && <p className="group-trips-feedback" role="status">{notice}</p>}
      {registrations.length ? <div className="group-trips-grid">{registrations.map(reg => (
        <article className="group-trip-card" key={reg.id}>
          {reg.trip.image_url && <img src={reg.trip.image_url} alt="" loading="lazy"/>}
          <div className="group-trip-card-body"><span className={`group-trip-status is-${reg.status}`}>{reg.status.replace("_", " ")}</span><h3>{reg.trip.title}</h3>
            <p><MapPin size={14}/>{reg.trip.destination}, {reg.trip.country}</p>
            <p><CalendarDays size={14}/>{dateLabel(reg.trip.start_date)} – {dateLabel(reg.trip.end_date)}</p>
            <p><UsersRound size={14}/>{reg.party_size} traveller{reg.party_size === 1 ? "" : "s"} on your registration</p>
            {reg.status !== "cancelled" && <button className="group-trip-cancel" disabled={busy} onClick={() => cancel(reg.id)}>Cancel registration</button>}
          </div>
        </article>
      ))}</div> : <div className="group-trips-empty"><UsersRound size={28}/><h3>Your next circle is waiting.</h3><p>You haven't joined an organised trip yet. Explore upcoming departures and meet fellow travellers.</p><a href="/trips/">Explore group trips <ArrowRight size={15}/></a></div>}
    </section>
  );

  return (
    <section className="group-trips" id="organised-group-trips">
      <div className="group-trips-heading"><div><p className="eyebrow">FIND YOUR CIRCLE</p><h2>Organised trips. New connections.</h2><p>Come on your own or bring someone along. Meet fellow travellers as you discover somewhere new.</p></div><UsersRound size={27}/></div>
      {error && <p className="group-trips-feedback is-error" role="alert">{error}</p>}
      {notice && <p className="group-trips-feedback" role="status">{notice}</p>}
      {trips.length ? <div className="group-trips-grid">{trips.map(trip => (
        <article className="group-trip-card" key={trip.id}>
          {trip.image_url ? <img src={trip.image_url} alt={trip.destination} loading="lazy"/> : <div className="group-trip-placeholder"><CompassIcon/></div>}
          <div className="group-trip-card-body">
            <span className="group-trip-kicker">{trip.tagline || "TRAVEL THROUGH US"}</span>
            <h3>{trip.title}</h3><p className="group-trip-destination"><MapPin size={14}/>{trip.destination}{trip.province ? `, ${trip.province}` : ""}</p>
            <p><CalendarDays size={14}/>{dateLabel(trip.start_date)} – {dateLabel(trip.end_date)}</p>
            <p><UsersRound size={14}/>{trip.travellers_joined} joined · {trip.spaces_remaining} spaces left</p>
            <div className="group-trip-card-bottom"><strong>{money(trip.price_per_person, trip.currency)} <small>/ person</small></strong>
              <button disabled={!trip.registration_open || trip.spaces_remaining < 1} onClick={() => {setSelected(trip);setPartySize(1);setError("");}}>{trip.registration_open && trip.spaces_remaining > 0 ? "Join this trip" : "Registration closed"} <ArrowRight size={15}/></button>
            </div>
          </div>
        </article>
      ))}</div> : <div className="group-trips-empty"><UsersRound size={28}/><h3>New journeys are being prepared.</h3><p>Our next organised departures will appear here once dates, group spaces and trip details are confirmed.</p></div>}
      {selected && <div className="group-trip-modal-backdrop" role="presentation" onMouseDown={event => {if (event.target === event.currentTarget) setSelected(null);}}>
        <section className="group-trip-modal" role="dialog" aria-modal="true" aria-labelledby="group-trip-modal-title">
          <button className="group-trip-modal-close" aria-label="Close registration" onClick={() => setSelected(null)}><X size={18}/></button>
          <p className="eyebrow">JOIN THE JOURNEY</p><h3 id="group-trip-modal-title">{selected.title}</h3>
          <p>{selected.description}</p>
          {!token && <p className="group-trips-feedback">You'll be asked to sign in or create an account before submitting your registration.</p>}
          <label>How many travellers? <input type="number" min="1" max={Math.min(12, selected.spaces_remaining)} value={partySize} onChange={e => setPartySize(Math.max(1, Math.min(Math.min(12, selected.spaces_remaining), Number(e.target.value) || 1)))}/></label>
          <label>Introduce yourself <textarea maxLength={500} rows={3} value={introduction} onChange={e => setIntroduction(e.target.value)} placeholder="A short introduction to share with the trip host (optional)."/></label>
          <label>Interests <input maxLength={300} value={interests} onChange={e => setInterests(e.target.value)} placeholder="e.g. hiking, food, art, photography"/></label>
          <p className="group-trip-privacy">Your introduction and interests are collected for trip coordination. Traveller identities and contact details are not displayed publicly.</p>
          <button className="group-trip-submit" disabled={busy || partySize < 1 || partySize > selected.spaces_remaining} onClick={register}>{busy ? "Submitting…" : token ? "Request to join" : "Sign in to continue"} <ArrowRight size={16}/></button>
        </section>
      </div>}
    </section>
  );
}

function CompassIcon() {
  return <UsersRound size={34}/>;
}
